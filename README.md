<div align="center">

<img src="assets/banner.svg" alt="MCP-Anything Banner" width="100%"/>

<br/>

[![Tests](https://img.shields.io/badge/Tests-929_Passing-brightgreen?style=for-the-badge&logo=pytest&logoColor=white)](https://github.com/Zaymadkid/mcp-anything)
[![Servers](https://img.shields.io/badge/MCP_Servers-7_Available-7c3aed?style=for-the-badge&logo=data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHZpZXdCb3g9IjAgMCAyNCAyNCI+PHBhdGggZmlsbD0id2hpdGUiIGQ9Ik0xMiAyQzYuNDggMiAyIDYuNDggMiAxMnM0LjQ4IDEwIDEwIDEwIDEwLTQuNDggMTAtMTBTMTcuNTIgMiAxMiAyeiIvPjwvc3ZnPg==)](https://github.com/Zaymadkid/mcp-anything)
[![CLI Bridge](https://img.shields.io/badge/CLI--Anything_Bridge-50%2B_CLIs-f59e0b?style=for-the-badge)](https://clianything.cc)
[![Python](https://img.shields.io/badge/Python-3.10%2B-blue?style=for-the-badge&logo=python&logoColor=white)](https://python.org)
[![FastMCP](https://img.shields.io/badge/FastMCP-2.0%2B-06b6d4?style=for-the-badge)](https://github.com/jlowin/fastmcp)
[![License](https://img.shields.io/badge/License-Apache_2.0-yellow?style=for-the-badge)](LICENSE)

<br/>

**AI agents deserve native tools — not subprocess hacks.**<br/>
**MCP-Anything turns any software into typed, discoverable, streaming MCP tools.**<br/>
Plus a full bridge to [clianything.cc](https://clianything.cc)'s 50+ CLI harnesses — all usable through MCP.

<br/>

[**Quick Start**](#-quick-start) · [**Servers**](#-available-servers) · [**CLI-Anything Bridge**](#-cli-anything-bridge) · [**Why MCP?**](#-why-mcp-over-cli) · [**Contribute**](#-contributing)

</div>

---

## ⚡ Why MCP Over CLI?

<img src="assets/mcp-vs-cli.svg" alt="MCP vs CLI Comparison" width="100%"/>

<br/>

CLI tools wrap software as subprocess commands. Agents must parse stdout, can't introspect parameters before calling, can't stream progress, and communicate only through pipes. **MCP is the protocol AI agents were designed to use.**

| | CLI Tools | **MCP-Anything** |
|---|---|---|
| Parameter discovery | Parse `--help` text | `list_tools()` → full JSON Schema |
| Type safety | String parsing | Pydantic validation before execution |
| Reading state | Run a command | MCP Resources — zero side effects |
| Guided workflows | Write yourself | MCP Prompts baked in |
| Progress on long ops | Wait for subprocess | Streaming via `Context.report_progress` |
| Remote execution | SSH + subprocess | SSE transport — run anywhere |
| Multi-client | One process | One server → many simultaneous agents |
| Error handling | Parse stderr | Structured MCP error codes |

---

## 🚀 Quick Start

**2 minutes to your first MCP tool call:**

### Install a server

```bash
pip install mcp-anything-blender   # or gimp, browser, libreoffice, obs, inkscape, clihub
```

### Add to your AI agent

<details open>
<summary><strong>Claude Desktop</strong></summary>

`~/Library/Application Support/Claude/claude_desktop_config.json` (macOS) or `%APPDATA%\Claude\claude_desktop_config.json` (Windows)

```json
{
  "mcpServers": {
    "blender": {
      "command": "python",
      "args": ["-m", "mcp_anything.blender"]
    },
    "gimp": {
      "command": "python",
      "args": ["-m", "mcp_anything.gimp"]
    },
    "browser": {
      "command": "python",
      "args": ["-m", "mcp_anything.browser"]
    },
    "clihub": {
      "command": "python",
      "args": ["-m", "mcp_anything.clihub"]
    }
  }
}
```

</details>

<details>
<summary><strong>OpenCode</strong></summary>

`~/.config/opencode/config.json`

```json
{
  "mcp": {
    "blender": { "type": "local", "command": ["python", "-m", "mcp_anything.blender"] },
    "gimp":    { "type": "local", "command": ["python", "-m", "mcp_anything.gimp"] },
    "browser": { "type": "local", "command": ["python", "-m", "mcp_anything.browser"] },
    "clihub":  { "type": "local", "command": ["python", "-m", "mcp_anything.clihub"] }
  }
}
```

</details>

<details>
<summary><strong>Cursor</strong></summary>

`.cursor/mcp.json`

```json
{
  "mcpServers": {
    "blender": { "command": "python", "args": ["-m", "mcp_anything.blender"] }
  }
}
```

</details>

<details>
<summary><strong>Windsurf / Codeium</strong></summary>

`~/.codeium/windsurf/mcp_config.json`

```json
{
  "mcpServers": {
    "blender": { "command": "python", "args": ["-m", "mcp_anything.blender"] }
  }
}
```

</details>

<details>
<summary><strong>Remote SSE server (advanced)</strong></summary>

Run MCP-Anything as a remote SSE server any agent can connect to:

```bash
# Start server on port 8080
python -m mcp_anything.blender --transport sse --port 8080

# Connect from any MCP client via URL
```

</details>

### Use MCP-Hub

```bash
pip install mcp-anything-hub

mcp-hub list                       # Browse all 7 native servers
mcp-hub search blender             # Find by keyword
mcp-hub install blender            # Install from registry
mcp-hub config blender claude      # Print ready-to-paste config
```

---

## 🛠️ Available Servers

<img src="assets/servers-grid.svg" alt="MCP-Anything Server Grid" width="100%"/>

<br/>

| Server | Software | Tools | Resources | Prompts | Tests |
|--------|----------|------:|----------:|--------:|------:|
| `mcp-anything-blender` | Blender 3D | 29 | 4 | 2 | **152** ✅ |
| `mcp-anything-gimp` | GIMP | 40 | 3 | 2 | **164** ✅ |
| `mcp-anything-browser` | Any Website | 36 | 4 | 3 | **127** ✅ |
| `mcp-anything-libreoffice` | LibreOffice | 41 | 3 | 3 | **150** ✅ |
| `mcp-anything-obs` | OBS Studio | 32 | 4 | 2 | **106** ✅ |
| `mcp-anything-inkscape` | Inkscape SVG | 30 | 3 | 2 | **123** ✅ |
| `mcp-anything-clihub` | CLI-Anything Bridge | 20 | 3 | 4 | **107** ✅ |
| **Total** | **7 servers** | **228** | **24** | **18** | **929** ✅ |

---

## 🔗 CLI-Anything Bridge

MCP-Anything includes a first-class bridge to [**clianything.cc**](https://clianything.cc) — the world's largest registry of agent-native CLI harnesses.

```bash
pip install mcp-anything-clihub
```

Add `mcp_anything.clihub` to your MCP config, then:

```python
# Browse 50+ CLI-Anything harnesses via MCP
cli_list()                                 # all available
cli_search(query="audio")                  # search by keyword
cli_by_category(category="3d")             # filter: image/audio/video/ai/office/web...
cli_registry_stats()                       # total: 50+ CLIs, breakdown by category

# Install any CLI-Anything harness
cli_install(name="audacity")               # pip installs cli-anything-audacity
cli_install(name="ollama")                 # pip installs cli-anything-ollama
cli_install(name="freecad")                # pip installs cli-anything-freecad

# Run CLI-Anything commands through MCP — get structured JSON back
cli_run("audacity", "project new --name Podcast")
cli_run("blender",  "scene new --name Scene --engine EEVEE")
cli_run("ollama",   "model list")
cli_run("zotero",   "library list")
cli_run("n8n",      "workflow list")

# Introspect any installed CLI
cli_help("audacity")
cli_command_help("blender", "render")

# Persistent multi-step sessions
sid = session_create("audacity")["session_id"]
session_send(sid, "project new --name MyPodcast")
session_send(sid, "track add --type audio --name Intro")
session_send(sid, "effect apply --name normalize")
```

**Available through the bridge:** Blender, GIMP, Audacity, Kdenlive, Krita, FreeCAD, LibreOffice, Zotero, Joplin, Obsidian, Ollama, ComfyUI, n8n, OBS Studio, Shotcut, Inkscape, Zoom, QGIS, Godot, Exa, WireMock, ChromaDB, and 30+ more — browse the full catalog at [clianything.cc](https://clianything.cc).

---

## 💡 Examples

### 🟠 Control Blender

```python
# Agent builds a product shot scene
scene_create(name="ProductShot", engine="CYCLES", samples=512)

object_add(mesh_type="plane", name="Floor", scale="10,10,0.01")
object_add(mesh_type="sphere", name="Product", location="0,0,1")

material_create(name="Chrome", metallic=1.0, roughness=0.05)
material_assign(material_index=0, object_index=1)

camera_add(location="5,5,3", rotation="60,0,45")
light_add(light_type="SUN", energy=3.0)

# Adds keyframes for animation
animation_add_keyframe(object_index=1, frame=1, prop="location", value="0,0,1")
animation_add_keyframe(object_index=1, frame=60, prop="location", value="0,0,2")

# Generate render script
render_execute(output_path="/tmp/product_shot.png")
# → {"command": "blender --background --python /tmp/render.py", "script_path": ...}
# Agent runs the command to actually render
```

### 🖼️ Edit Images with GIMP

```python
# Agent creates a social media graphic
image_create(width=1200, height=630, mode="RGB", background="#1a1a2e", name="SocialCard")

layer_add(name="Background", layer_type="raster")
layer_add(name="Title", layer_type="raster")
layer_add(name="Accent", opacity=80)

text_add(x=60, y=200, text="MCP-Anything", font="Sans Bold", size=72, color="#a78bfa")
text_add(x=60, y="280", text="Making ALL Software MCP-Native", size=28, color="#94a3b8")

filter_apply(layer_index=0, filter_name="vignette", radius=0.8)
filter_brightness_contrast(layer_index=1, brightness=20, contrast=30)

export_image(output_path="/tmp/social_card.png", fmt="PNG")
# → {"script_path": ..., "command": "gimp -i -b '(load ...)'"}
```

### 🌐 Automate Any Website

```python
# Agent scrapes product data from a website
page_navigate(url="https://store.example.com/products")

# Read current page state without a tool call — via MCP Resource
# GET browser://page/current → title, URL, element count

# Extract all product links
links = content_extract_links()          # → [{"text": "Product A", "href": "..."}]

# Scrape a data table
table = content_extract_table(selector="#products-table")

# Take a screenshot for verification
page_screenshot(output_path="/tmp/products.png")

# Agent then navigates to a product and fills a form
page_navigate(url=links[0]["href"])
element_fill(selector="#quantity", value="3")
form_submit(selector="#add-to-cart")
cookie_set(name="session", value="abc123", domain="store.example.com")
```

### 📄 Create an Office Report

```python
# Agent writes a full business report
doc_create(title="Q4 2026 Revenue Report", author="AI Agent")

doc_heading_add(text="Executive Summary", level=1)
doc_paragraph_add(text="Revenue grew 32% YoY driven by enterprise adoption.", bold=False)

doc_heading_add(text="Key Metrics", level=2)
doc_table_add(rows=5, cols=3, headers=["Metric", "Q3 2026", "Q4 2026"])
doc_table_cell_set(table_index=2, row=0, col=0, value="Revenue")
doc_table_cell_set(table_index=2, row=0, col=1, value="$2.1M")
doc_table_cell_set(table_index=2, row=0, col=2, value="$2.8M")
doc_table_cell_set(table_index=2, row=1, col=0, value="Users")
doc_table_cell_set(table_index=2, row=1, col=1, value="4,200")
doc_table_cell_set(table_index=2, row=1, col=2, value="5,800")

doc_heading_add(text="Recommendations", level=2)
doc_paragraph_add(text="Expand enterprise tier. Launch in EU market.", bold=True)

export_document(output_path="/tmp/q4_report.pdf", fmt="PDF")
# → {"command": "soffice --headless --convert-to pdf ..."}
```

### 🎬 Manage OBS Studio

```python
# Agent sets up a streaming scene
scene_create(state=_state, name="MainStream")
source_add(state=_state, scene_name="MainStream", source_type="display_capture", name="Desktop")
source_add(state=_state, scene_name="MainStream", source_type="video_capture", name="Webcam")
source_set_position(state=_state, scene_name="MainStream", source_name="Webcam", x=1600, y=850)
source_set_size(state=_state, scene_name="MainStream", source_name="Webcam", width=320, height=180)

stream_configure(state=_state, service="twitch", key="live_xxxxxxxx")
stream_start(state=_state)
# → {"active": true, "started_at": 1752163200.0}
```

---

## 🏗️ Architecture

<img src="assets/architecture.svg" alt="MCP-Anything Architecture" width="100%"/>

<br/>

### How It Works

Every harness follows the same clean, composable structure:

```
<software>/agent-harness/
├── <SOFTWARE>.md                # Software SOP: architecture, data model, operations
├── setup.py                     # pip install mcp-anything-<software>
├── mcp-config.json              # Ready-to-paste configs for Claude, OpenCode, Cursor
└── mcp_anything/                # PEP 420 namespace package (NO __init__.py)
    └── <software>/
        ├── __init__.py
        ├── __main__.py          # python -m mcp_anything.<software>
        ├── server.py            # FastMCP: @mcp.tool(), @mcp.resource(), @mcp.prompt()
        ├── state.py             # MCPState: 50-level undo/redo, JSON persistence
        └── core/                # Domain modules — pure dict operations
            └── tests/
                └── test_tools.py  # 100+ tests, zero external dependencies
```

### State Management

Every harness maintains persistent sessions via `MCPState`:
- **50-level undo/redo** — deep-copy snapshots before every mutation
- **JSON file persistence** — save/load project state
- **Modified tracking** — know what's changed since last save

```python
# Undo any mistake at any time
session_undo()    # → {"undone": "Add object: cube", "undo_levels": 49}
session_redo()    # → {"redone": "Add object: cube", "redo_levels": 0}
session_status()  # → {"has_project": true, "modified": true, "undo_levels": 3}
```

### MCP-Specific Advantages

**Typed parameters** — every tool has full JSON Schema agents discover without `--help`:
```python
@mcp.tool()
def object_add(
    mesh_type: Annotated[str, Field(description="cube, sphere, cylinder, cone, plane, torus, monkey, empty")],
    name:      Annotated[Optional[str], Field(description="Object name (auto-generated if omitted)")] = None,
    location:  Annotated[Optional[str], Field(description="Position as 'x,y,z' — e.g. '0,0,1'")] = None,
) -> dict:
    """Add a 3D primitive to the current scene. Returns the created object dict."""
```

**Resources** — read state without side effects, no undo stack impact:
```python
@mcp.resource("blender://scene/current")
def current_scene() -> str:
    """Current scene state — always fresh, never mutates anything."""
    return json.dumps(scene_mod.get_scene_info(_state.project))
```

**Streaming** — long operations report progress back to agents in real time:
```python
@mcp.tool()
async def render_execute_stream(output_path: str, ctx: Context) -> dict:
    await ctx.report_progress(0, 100, "Initializing render...")
    await ctx.report_progress(50, 100, "Generating bpy script...")
    await ctx.report_progress(100, 100, "Complete")
    return {"script_path": ..., "command": ...}
```

---

## 📊 Test Results

All 929 tests pass across every harness and Python version:

```
blender      ████████████████████  152 passed
gimp         █████████████████████  164 passed
browser      ████████████████       127 passed
libreoffice  ████████████████████   150 passed
obs          █████████████          106 passed
inkscape     ████████████████       123 passed
clihub       █████████████          107 passed
─────────────────────────────────────────────
TOTAL        929 passed  ·  0 failed  ✅
```

Run them yourself:
```bash
git clone https://github.com/Zaymadkid/mcp-anything.git
cd mcp-anything

pip install pytest fastmcp pydantic
pip install -e blender/agent-harness/ -e gimp/agent-harness/ \
            -e browser/agent-harness/ -e libreoffice/agent-harness/ \
            -e obs/agent-harness/ -e inkscape/agent-harness/ \
            -e clihub/agent-harness/

pytest blender/agent-harness/ gimp/agent-harness/ browser/agent-harness/ \
       libreoffice/agent-harness/ obs/agent-harness/ inkscape/agent-harness/ \
       clihub/agent-harness/ -v
```

CI runs on every push across Python 3.10, 3.11, and 3.12.

---

## 🔧 Generate New MCP Servers

When a server doesn't exist yet, generate one with our 7-phase methodology.

### Using OpenCode

```bash
# Install the commands
cp opencode-commands/*.md ~/.config/opencode/commands/
cp HARNESS.md ~/.config/opencode/commands/

# Generate a complete MCP server (all 7 phases)
/mcp-anything /path/to/software

# Expand an existing server
/mcp-anything-refine /path/to/software "add more filter operations"

# Run the test suite
/mcp-anything-test /path/to/software
```

### Methodology Overview (HARNESS.md)

| Phase | What Happens | Output |
|-------|-------------|--------|
| 1. Analysis | Study the software's architecture and data model | `<SOFTWARE>.md` SOP |
| 2. Architecture | Design tool groups, resources, prompts | Architecture in SOP |
| 3. Implementation | Build FastMCP server with typed tools | `server.py`, `core/*.py` |
| 4. Test Planning | Plan unit + integration coverage | `TEST.md` Part 1 |
| 5. Test Implementation | Write 100+ tests, all passing | `tests/test_tools.py` |
| 6. SKILL.md | Generate AI-discoverable skill definition | `skills/*/SKILL.md` |
| 7. Publishing | Package and install | `setup.py`, pip install |

---

## 📦 Installation Reference

```bash
# Native MCP servers
pip install mcp-anything-blender     # Blender 3D
pip install mcp-anything-gimp        # GIMP image editing
pip install mcp-anything-browser     # Browser automation
pip install mcp-anything-libreoffice # LibreOffice suite
pip install mcp-anything-obs         # OBS Studio
pip install mcp-anything-inkscape    # Inkscape SVG
pip install mcp-anything-clihub      # CLI-Anything bridge (50+ CLIs)

# MCP-Hub (browse and install all)
pip install mcp-anything-hub
mcp-hub list
mcp-hub install <name>
```

---

## 🤝 Contributing

We welcome new MCP server harnesses for any software.

**Requirements for a new harness:**
- 100+ passing tests (more = better)
- Typed parameters with `Annotated[type, Field(description="...")]`
- At least 2 `@mcp.resource()` decorators for reading state
- At least 1 `@mcp.prompt()` for a guided workflow
- `setup.py` with package name `mcp-anything-<software>`
- `mcp-config.json` with Claude Desktop and OpenCode configs
- `skills/mcp-anything-<software>/SKILL.md`

**Steps:**
1. Read [`HARNESS.md`](HARNESS.md) — the complete generation spec
2. Follow the 7 phases
3. Ensure all tests pass
4. Submit a PR using our [PR template](.github/PULL_REQUEST_TEMPLATE.md)

See [`CONTRIBUTING.md`](CONTRIBUTING.md) for the full guide.

---

## 🛡️ Security

See [`SECURITY.md`](SECURITY.md). The `cli_run()` tool in the clihub harness runs subprocess commands — do not expose the MCP server to untrusted clients without proper sandboxing.

---

## 📄 License

Apache 2.0 — see [`LICENSE`](LICENSE)

---

<div align="center">

**Built to make AI agents first-class citizens of every software ecosystem.**

*MCP-Anything · [GitHub](https://github.com/Zaymadkid/mcp-anything) · [CLI-Anything Bridge](https://clianything.cc)*

</div>
