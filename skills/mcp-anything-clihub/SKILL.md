# Skill: mcp-anything-clihub

## Purpose

Use this skill when controlling any application through the **CLI-Hub MCP server**,
which bridges the entire [CLI-Anything](https://clianything.cc) ecosystem (50+ tools)
into MCP protocol. Use it for tasks like image editing, 3D modeling, audio editing,
video editing, AI inference, office automation, and more.

## When to Use

- User wants to edit images, audio, video, or 3D models via MCP tools
- User wants to run Blender, GIMP, Audacity, LibreOffice, Ollama, or any CLI-Anything harness
- User asks "what CLI tools can I use?" or wants to browse available tools
- Any task that could be done with a desktop application

## Standard Workflow

### Step 1 — Discover
```python
# Find the right tool
cli_search(query="image editor")        # search by keyword
cli_categories()                         # list all categories
cli_by_category(category="3d")          # browse by category
cli_registry_stats()                     # overview of all 50+ tools
```

### Step 2 — Learn
```python
# Get details before installing
cli_info(name="gimp")                   # full info, install_cmd, entry_point
cli_is_installed(name="gimp")           # check if already installed
```

### Step 3 — Install
```python
cli_install(name="gimp")                # installs via pip
cli_list_installed()                     # verify installed
```

### Step 4 — Explore Commands
```python
cli_help(cli_name="gimp")              # full --help output
cli_command_help(cli_name="gimp", command="layer")  # help for a subcommand
```

### Step 5 — Execute
```python
# Run commands (always returns structured JSON)
cli_run(cli_name="gimp", command="project new --width 1920 --height 1080")
cli_run(cli_name="gimp", command="layer add --name Background")
cli_run(cli_name="gimp", command="image export --path /tmp/output.png")
```

### Step 6 — Sessions (Optional)
For multi-step stateful workflows:
```python
s = session_create(cli_name="gimp")
session_send(session_id=s["session_id"], command="project new --width 800 --height 600")
session_send(session_id=s["session_id"], command="layer add --name BG")
session_info(session_id=s["session_id"])   # check history
session_close(session_id=s["session_id"])
```

## CLI-Anything Categories

| Category | Tools |
|----------|-------|
| 3d | blender, freecad |
| image | gimp, krita, inkscape, darktable |
| audio | audacity, ardour |
| video | kdenlive, shotcut, obs |
| office | libreoffice, zotero |
| ai | ollama, comfyui, bark, whisper |
| devops | pm2, jumpserver, portainer |
| web | browser, exa, firecrawl |
| dev | code, cursor, zed |

## Tool Reference

### Registry Tools
| Tool | Purpose |
|------|---------|
| `cli_list()` | List all 50+ CLI-Anything harnesses |
| `cli_search(query)` | Search by keyword |
| `cli_info(name)` | Get info about a specific CLI |
| `cli_categories()` | List all categories |
| `cli_by_category(category)` | Filter by category |
| `cli_registry_stats()` | Registry overview stats |

### Install Tools
| Tool | Purpose |
|------|---------|
| `cli_install(name)` | Install a harness via pip |
| `cli_uninstall(name)` | Uninstall a harness |
| `cli_list_installed()` | List installed harnesses |
| `cli_is_installed(name)` | Check if harness is installed |

### Run Tools
| Tool | Purpose |
|------|---------|
| `cli_run(cli_name, command, timeout)` | Run any CLI-Anything command |
| `cli_help(cli_name)` | Get --help output |
| `cli_command_help(cli_name, command)` | Help for a specific subcommand |

### Session Tools
| Tool | Purpose |
|------|---------|
| `session_create(cli_name)` | Create a REPL session |
| `session_send(session_id, command)` | Send command to session |
| `session_info(session_id)` | Get session info |
| `session_close(session_id)` | Close a session |
| `session_list()` | List all sessions |

## Key Behaviors

1. **cli_run always adds `--json`** — output is always structured JSON
2. **Sessions are stateless one-shots** — each send_command runs independently
3. **Registry is cached 1 hour** — use `refresh=True` to force update
4. **Install before run** — always `cli_install` before `cli_run`

## Common Patterns

### Blender 3D Rendering
```python
cli_install("blender")
cli_run("blender", "scene new --name MyScene --engine CYCLES")
cli_run("blender", "object add cube --name MyCube")
cli_run("blender", "material create --name Red --color 1,0,0,1")
result = cli_run("blender", "render execute /tmp/output.png")
# Execute the returned blender --background --python command
```

### GIMP Image Editing
```python
cli_install("gimp")
cli_run("gimp", "project new --width 1920 --height 1080")
cli_run("gimp", "layer add --name Background --fill white")
cli_run("gimp", "image export --path /tmp/result.png")
```

### Ollama AI Chat
```python
cli_install("ollama")
cli_run("ollama", "model pull llama3.2")
cli_run("ollama", "chat start --model llama3.2 --prompt 'Hello world'")
```

## Error Handling

- If `cli_run` returns `"error": "not installed"` → call `cli_install` first
- If `cli_install` returns `"status": "failed"` → check stderr for details
- If `session_send` raises `KeyError` → session expired, recreate it
- If a command times out → increase `timeout` parameter (max 300s)

## Installation

```bash
cd clihub/agent-harness
pip install -e .
python -m mcp_anything.clihub
```

Add to MCP config (opencode):
```json
{
  "mcp": {
    "clihub": {
      "type": "local",
      "command": ["python", "-m", "mcp_anything.clihub"]
    }
  }
}
```
