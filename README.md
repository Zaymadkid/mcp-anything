<h1 align="center">
  MCP-Anything: Making ALL Software MCP-Native
</h1>

<p align="center">
  <strong>AI agents deserve native tools — not subprocess hacks.<br>
  MCP-Anything turns any software into typed, discoverable, streaming MCP tools.</strong>
</p>

<p align="center">
  <a href="#-quick-start"><img src="https://img.shields.io/badge/Quick_Start-2_min-blue?style=for-the-badge" alt="Quick Start"></a>
  <a href="#-available-servers"><img src="https://img.shields.io/badge/Servers-7_Available-ff69b4?style=for-the-badge" alt="Servers"></a>
  <a href="#-test-results"><img src="https://img.shields.io/badge/Tests-929_Passing-brightgreen?style=for-the-badge" alt="Tests"></a>
  <a href="#-cli-anything-bridge"><img src="https://img.shields.io/badge/CLI--Anything-50%2B_CLIs_via_MCP-orange?style=for-the-badge" alt="CLI-Anything Bridge"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-Apache_2.0-yellow?style=for-the-badge" alt="License"></a>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/python-≥3.10-blue?logo=python&logoColor=white">
  <img src="https://img.shields.io/badge/fastmcp-≥2.0-green">
  <img src="https://img.shields.io/badge/protocol-MCP-blueviolet">
  <img src="https://img.shields.io/badge/transport-stdio_|_SSE-orange">
  <img src="https://img.shields.io/badge/output-typed_JSON-brightgreen">
  <img src="https://img.shields.io/badge/schemas-Pydantic-red">
</p>

---

## Why MCP Over CLI?

CLI-based agent tools (like CLI-Anything) wrap software as subprocess commands. Agents must parse stdout, can't introspect parameters before calling, can't stream progress, and can only communicate through pipes.

**MCP is the protocol AI agents were born to use.**

| Feature | CLI Tools | MCP-Anything |
|---------|-----------|--------------|
| **Parameter discovery** | Read `--help` output | Introspect JSON Schema natively |
| **Type safety** | String parsing | Pydantic validation before execution |
| **Error handling** | Parse stderr | Structured MCP error codes |
| **State reading** | Call a command | MCP Resources (read-only, zero side effects) |
| **Guided workflows** | Write prompts yourself | MCP Prompts baked in |
| **Progress updates** | Wait for subprocess | Streaming via `Context.report_progress` |
| **Remote execution** | SSH + subprocess | SSE transport, runs anywhere |
| **Multi-client** | One process at a time | One server, many simultaneous agents |
| **Schema introspection** | Parse `--help` text | `list_tools()` returns full JSON Schema |
| **Integration** | Install + add to PATH | Add one line to MCP client config |

**Bottom line:** CLI tools are _wrappers_. MCP tools are _native interfaces_.

---

## Quick Start

### Install a server

```bash
pip install mcp-anything-blender
```

### Add to Claude Desktop

`~/Library/Application Support/Claude/claude_desktop_config.json`:
```json
{
  "mcpServers": {
    "blender": {
      "command": "python",
      "args": ["-m", "mcp_anything.blender"]
    }
  }
}
```

### Add to OpenCode

`~/.config/opencode/config.json`:
```json
{
  "mcp": {
    "blender": {
      "type": "local",
      "command": ["python", "-m", "mcp_anything.blender"]
    }
  }
}
```

### Add to Cursor

`.cursor/mcp.json`:
```json
{
  "mcpServers": {
    "blender": {
      "command": "python",
      "args": ["-m", "mcp_anything.blender"]
    }
  }
}
```

Now your agent has direct, typed access to Blender. No subprocess. No parsing. No wrappers.

---

## Browse & Install with MCP-Hub

```bash
pip install mcp-anything-hub

mcp-hub list                     # Browse all available MCP servers
mcp-hub search image             # Search by keyword
mcp-hub info blender             # Detailed info
mcp-hub install blender          # pip install + registry entry
mcp-hub config blender claude    # Print the MCP client config snippet
```

---

## Available Servers

| Server | Software | Tools | Resources | Prompts | Tests |
|--------|----------|-------|-----------|---------|-------|
| **blender** | Blender 3D | 29 | 4 | 2 | ✅ 152 |
| **gimp** | GIMP | 40 | 3 | 2 | ✅ 164 |
| **browser** | Any Website | 36 | 4 | 3 | ✅ 127 |
| **libreoffice** | LibreOffice | 41 | 3 | 3 | ✅ 150 |
| **obs** | OBS Studio | 32 | 4 | 2 | ✅ 106 |
| **inkscape** | Inkscape/SVG | 30 | 3 | 2 | ✅ 123 |
| **clihub** | [clianything.cc](https://clianything.cc) | 20 | 3 | 4 | ✅ 107 |
| **Total** | **7 servers + 50 bridged CLIs** | **228 tools** | **24 resources** | **18 prompts** | **✅ 929** |

---

## What Makes MCP-Anything Different

### Typed Parameters — Agents Know What to Pass Before Calling

```python
# Every tool has full JSON Schema. No guessing, no --help parsing.
@mcp.tool()
def object_add(
    mesh_type: Annotated[str, Field(description="cube, sphere, cylinder, cone, plane, torus, monkey, empty")],
    name: Annotated[Optional[str], Field(description="Object name (auto-generated if omitted)")] = None,
    location: Annotated[Optional[str], Field(description="Position as 'x,y,z' — e.g. '0,0,1'")] = None,
) -> dict:
    """Add a 3D primitive to the current scene."""
```

When an agent calls `list_tools()`, it gets the full schema — type, description, constraints, defaults. No `--help` required.

### Resources — Read State Without Side Effects

```python
# Agents can READ state without calling a tool
@mcp.resource("blender://scene/current")
def current_scene() -> str:
    """Current scene info — always available, never mutates state."""
    return json.dumps(scene_mod.get_scene_info(_state.project))
```

CLI tools require calling a command to read state. MCP Resources are pure reads — no undo stack impact, no session side effects.

### Streaming Progress — Long Operations Report Back

```python
@mcp.tool()
async def render_execute_stream(output_path: str, ctx: Context) -> dict:
    """Render with progress updates streamed back to the agent."""
    await ctx.report_progress(0, 100, "Initializing render...")
    # ... build scene ...
    await ctx.report_progress(50, 100, "Generating bpy script...")
    # ... generate script ...
    await ctx.report_progress(100, 100, "Complete")
    return {"script_path": ..., "command": ...}
```

No CLI tool can do this. Agents get real-time feedback on long operations.

### Prompts — Guided Workflows Baked In

```python
@mcp.prompt()
def render_workflow(output_path: str = "/tmp/render.png") -> str:
    """Complete render workflow — agent gets step-by-step guidance."""
    return """
    1. scene_create(name="Scene", engine="CYCLES")
    2. object_add(mesh_type="cube")
    3. material_create(name="Material", color="0.8,0.1,0.1,1")
    4. material_assign(material_index=0, object_index=0)
    5. render_settings(samples=128)
    6. render_execute(output_path="{output_path}")
    """.format(output_path=output_path)
```

### SSE Transport — Run on a Server, Access from Anywhere

```bash
# Start as remote SSE server
python -m mcp_anything.blender --transport sse --port 8080

# Any MCP client connects via URL
```

No CLI tool runs remotely without SSH and subprocess management.

---

## Examples

### Control Blender

```python
# Agent creates a product shot
scene_create(name="ProductShot", engine="CYCLES", samples=256)

object_add(mesh_type="plane", name="Floor", scale="10,10,0.01")
object_add(mesh_type="sphere", name="Product", location="0,0,1")

material_create(name="Chrome", metallic=1.0, roughness=0.05)
material_assign(material_index=0, object_index=1)

camera_add(location="5,5,3", rotation="60,0,45")
light_add(light_type="SUN", energy=3.0)

render_execute(output_path="/tmp/product_shot.png")
# Returns: {"command": "blender --background --python /tmp/render.py", ...}
```

### Automate Any Website

```python
# Agent scrapes a website
page_navigate(url="https://example.com/products")

# Read current page state via Resource (no tool call needed)
# Access: browser://page/current

# Extract data
links = content_extract_links()
table = content_extract_table(selector="#products-table")
screenshot = page_screenshot(output_path="/tmp/products.png")
```

### Automate Login Flow

```python
# Agent logs into a web app
page_navigate(url="https://app.example.com/login")
element_fill(selector="#email", value="user@example.com")
element_fill(selector="#password", value="secret")
form_submit(selector="form#login-form")

# Store session cookie
cookies = cookie_list()
cookie_set(name="session", value=cookies[0]["value"])
```

### Create an Office Document

```python
# Agent writes a report
doc_create(title="Q4 Report", author="Agent")
doc_heading_add(text="Executive Summary", level=1)
doc_paragraph_add(text="Revenue increased 32% year-over-year.", bold=False)

doc_heading_add(text="Key Metrics", level=2)
doc_table_add(rows=4, cols=3, headers=["Metric", "Q3", "Q4"])
doc_table_cell_set(table_index=2, row=0, col=0, value="Revenue")
doc_table_cell_set(table_index=2, row=0, col=1, value="$2.1M")
doc_table_cell_set(table_index=2, row=0, col=2, value="$2.8M")

export_document(output_path="/tmp/q4_report.pdf", fmt="PDF")
```

### Design SVG Graphics

```python
# Agent designs a logo
doc_new(width=400, height=200, units="px", name="Logo")
elem_add_rect(x=10, y=10, width=380, height=180, rx=20, ry=20)
style_fill(index=0, color="#1a1a2e", opacity=1.0)
elem_add_text(x=60, y=120, text="MCP-Anything", font_size=48)
style_fill(index=1, color="#ffffff")
export_info(output_path="/tmp/logo.png", fmt="PNG")
```

---

## CLI-Anything Bridge

MCP-Anything includes a bridge to [CLI-Anything](https://clianything.cc) — giving you access to their entire ecosystem of 50+ CLI harnesses, all usable through MCP tools. No subprocess knowledge needed.

```bash
pip install mcp-anything-clihub
```

Add to MCP config and you get:

```python
# Browse 50+ CLI-Anything harnesses
cli_list()                          # all available CLIs
cli_search(query="audio")           # search by keyword
cli_by_category(category="3d")      # filter by category
cli_registry_stats()                # total count, breakdown

# Install any CLI-Anything harness
cli_install(name="audacity")        # pip installs it
cli_install(name="blender")
cli_install(name="ollama")

# Run any CLI-Anything command via MCP — get structured JSON back
cli_run("audacity", "project new --name MyPodcast")
cli_run("blender", "scene new --name Scene --engine EEVEE")
cli_run("ollama", "model list")
cli_run("gimp", "project new --width 1920 --height 1080 -o poster.json")

# Get help on any installed CLI
cli_help("audacity")
cli_command_help("blender", "render")

# Persistent sessions for multi-step workflows
sid = session_create("blender")["session_id"]
session_send(sid, "scene new --name ProductShot")
session_send(sid, "object add cube --name Product")
session_send(sid, "render execute /tmp/output.png")
```

**What this gives you:** Every CLI-Anything harness — Blender, GIMP, Audacity, Kdenlive, Krita, FreeCAD, LibreOffice, Zotero, Ollama, ComfyUI, n8n, and 40+ more — instantly accessible through typed MCP tools. Browse the full catalog at [clianything.cc](https://clianything.cc).

---

## Generate New MCP Servers

When a server doesn't exist yet, generate one using our 7-phase methodology.

### OpenCode

```bash
# Install the commands
cp opencode-commands/*.md ~/.config/opencode/commands/
cp HARNESS.md ~/.config/opencode/commands/

# Generate a new server
/mcp-anything /path/to/software
/mcp-anything-refine /path/to/software "add more filter operations"
/mcp-anything-test /path/to/software
```

### Claude Code / Other Agents

Read `HARNESS.md` — the complete 7-phase specification for generating MCP servers for any software. It covers architecture design, FastMCP implementation patterns, test strategies, skill generation, and publishing.

---

## Architecture

Each harness follows the same clean structure:

```
<software>/agent-harness/
├── <SOFTWARE>.md              # Software SOP and architecture analysis
├── setup.py                   # pip install mcp-anything-<software>
├── mcp-config.json            # Ready-to-paste MCP client configs
└── mcp_anything/              # PEP 420 namespace (NO __init__.py)
    └── <software>/
        ├── __init__.py
        ├── __main__.py        # python -m mcp_anything.<software>
        ├── server.py          # FastMCP server — all tools, resources, prompts
        ├── state.py           # MCPState — 50-level undo/redo, JSON persistence
        └── core/              # Domain modules (pure dict operations)
            └── tests/
                └── test_tools.py  # 100+ tests per harness
```

**Namespace packages:** All servers install under `mcp_anything.*` (PEP 420). Multiple servers coexist in the same Python environment without conflicts.

**State management:** Every harness uses `MCPState` — a 50-level undo/redo stack with deep-copy snapshots and JSON file persistence. Call `session_undo()` any time.

---

## Test Results

```
blender      152 passed
gimp         164 passed
browser      127 passed
libreoffice  150 passed
obs          106 passed
inkscape     123 passed
clihub       107 passed
─────────────────────────
TOTAL        929 passed   ✅ 0 failed
```

Run all tests:
```bash
for d in blender gimp browser libreoffice obs inkscape; do
  echo "=== $d ===" && cd $d/agent-harness && python -m pytest --tb=short && cd ../..
done
```

---

## What Can You Do with MCP-Anything?

| Category | Examples | Key Advantage |
|----------|----------|---------------|
| **3D & Creative** | Blender scenes, GIMP compositing, Inkscape vector design | Schema-validated parameters, streaming render progress |
| **Websites & Web Apps** | Scrape any site, automate forms, extract tables, manage cookies | Full Playwright integration with typed tool parameters |
| **Office & Documents** | Write reports, build spreadsheets, create presentations, export PDF | Three document types in one server |
| **Live Streaming** | OBS scene control, recording, streaming to Twitch/YouTube | Direct state management, no WebSocket complexity |
| **Any New Software** | Run `/mcp-anything <software>` to generate a server | HARNESS.md 7-phase methodology |

---

## When to Use MCP-Anything

| Situation | What to Do |
|-----------|------------|
| Need agents to control Blender | `pip install mcp-anything-blender`, add to MCP config |
| Need to automate a website | `pip install mcp-anything-browser`, use page/element tools |
| Need to generate an Office report | `pip install mcp-anything-libreoffice`, use doc_create |
| Need to stream your screen | `pip install mcp-anything-obs`, use recording tools |
| No server exists for your software | Read `HARNESS.md`, run `/mcp-anything <path>` |

---

## Contributing

To add a new MCP server harness:

1. Read `HARNESS.md` — the complete generation spec
2. Follow the 7-phase methodology
3. Use FastMCP (`pip install fastmcp`)
4. Write 100+ tests (all must pass)
5. Name the package `mcp-anything-<software>`
6. Submit a PR — registry updates instantly

---

## License

Apache 2.0
