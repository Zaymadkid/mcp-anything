<div align="center">

<img src="assets/banner.svg" alt="MCP-Anything Banner" width="100%"/>

<br/>

[![Tests](https://img.shields.io/badge/Tests-1069_Passing-brightgreen?style=for-the-badge&logo=pytest&logoColor=white)](https://github.com/Zaymadkid/mcp-anything)
[![Generator](https://img.shields.io/badge/Generator-Any_Software→MCP-7c3aed?style=for-the-badge)](HARNESS.md)
[![Pre-built](https://img.shields.io/badge/Pre--built_Servers-9_Available-06b6d4?style=for-the-badge)](https://github.com/Zaymadkid/mcp-anything#-optional-pre-built-servers)
[![Python](https://img.shields.io/badge/Python-3.10%2B-blue?style=for-the-badge&logo=python&logoColor=white)](https://python.org)
[![License](https://img.shields.io/badge/License-Apache_2.0-yellow?style=for-the-badge)](LICENSE)

<br/>

**Tell your AI: "Make me an MCP server for [any software]" — and it builds one.**<br/>
**MCP-Anything is the generator. The pre-built servers are just examples of what it can make.**

<br/>

[**How It Works**](#-how-it-works) · [**Install the Generator**](#-install-the-generator) · [**Pre-built Servers**](#-optional-pre-built-servers) · [**All IDEs**](#-supported-everywhere)

</div>

---

## What Is MCP-Anything?

**MCP-Anything is a generator.** You give it any software — Blender, Audacity, Godot, a CLI tool, a REST API, anything — and your AI agent builds a complete MCP server for it. Typed tools, resources, prompts, tests, and a pip-installable package. Done.

The pre-built servers (Blender, GIMP, Godot, Unity, etc.) are just examples of what the generator produces. **You don't have to use them.** If you want Blender, install it separately. If you want something else, generate it.

---

## How It Works

```
You: "Make me an MCP server for Audacity"
         ↓
Your AI reads HARNESS.md (the generation spec)
         ↓
Analyzes the software → Designs tools → Writes FastMCP server
         ↓
mcp-anything-audacity is ready
pip install it → add to MCP config → done
```

The generator follows a 7-phase methodology in `HARNESS.md`:

| Phase | What happens |
|-------|-------------|
| 1 — Analysis | AI studies the software's architecture and data model |
| 2 — Design | Designs tool groups, resources, and prompts |
| 3 — Implementation | Writes the FastMCP server with typed tools |
| 4 — Test Planning | Plans unit + integration test coverage |
| 5 — Tests | Writes 100+ passing tests |
| 6 — Skill | Generates `SKILL.md` for agent discovery |
| 7 — Package | Creates `setup.py`, installs as `mcp-anything-<software>` |

---

## Install the Generator

### OpenCode (Recommended)

```bash
# Copy the generator commands to OpenCode
cp opencode-commands/*.md ~/.config/opencode/commands/
cp HARNESS.md ~/.config/opencode/commands/
```

Then just say it:
```
/mcp-anything audacity
/mcp-anything https://github.com/audacity/audacity
/mcp-anything "the Ollama REST API"
/mcp-anything "my company's internal Python CLI"
```

```bash
# Refine an existing server
/mcp-anything-refine ./audacity "add more filter operations"

# Run the tests
/mcp-anything-test ./audacity
```

### Other IDEs

The generator is just `HARNESS.md` + instructions. Any AI that can read a file can use it.

**Claude Code / Claude Desktop:**
```bash
# Clone the repo and reference HARNESS.md in your context
git clone https://github.com/Zaymadkid/mcp-anything.git
# Then tell your AI: "Read HARNESS.md and generate an MCP server for [software]"
```

**Cursor / Windsurf / Cline:**
Add `HARNESS.md` to your project context, then prompt the AI.

**Any agent:**
```
Read HARNESS.md from https://github.com/Zaymadkid/mcp-anything
Then generate a complete MCP server harness for [software name or GitHub URL]
Follow all 7 phases and produce a pip-installable mcp-anything-<software> package.
```

---

## What Gets Generated

Every generated server includes:

```
<software>/agent-harness/
├── <SOFTWARE>.md          # Architecture analysis
├── setup.py               # pip install mcp-anything-<software>
├── mcp-config.json        # Ready-to-paste config for Claude, OpenCode, Cursor
└── mcp_anything/
    └── <software>/
        ├── server.py      # FastMCP: @mcp.tool(), @mcp.resource(), @mcp.prompt()
        ├── state.py       # 50-level undo/redo, JSON persistence
        ├── core/          # Domain modules — pure Python, no deps
        └── tests/
            └── test_tools.py  # 100+ tests, all passing
```

**What "typed MCP tools" means:**

```python
# Generated tool — agent knows EXACTLY what to pass before calling
@mcp.tool()
def track_add(
    name: Annotated[str, Field(description="Track name")],
    track_type: Annotated[str, Field(description="mono, stereo, or midi")] = "stereo",
    sample_rate: Annotated[int, Field(description="Sample rate in Hz", ge=8000)] = 44100,
) -> dict:
    """Add a new audio track. Returns track info dict."""
    ...

# Generated resource — read state without side effects
@mcp.resource("audacity://project/current")
def current_project() -> str:
    """Current project state — always available, never mutates anything."""
    ...

# Generated prompt — step-by-step workflow guide
@mcp.prompt()
def podcast_workflow(output: str = "/tmp/podcast.mp3") -> str:
    """Guide agent through a full podcast production workflow."""
    ...
```

---

## CLI-Anything Bridge

If you want access to [CLI-Anything's 50+ harnesses](https://clianything.cc) through MCP (instead of CLI subprocess), the `clihub` server bridges them:

```bash
pip install mcp-anything-clihub
```

```python
cli_search(query="audio")           # find CLI-Anything harnesses
cli_install(name="audacity")        # pip install the CLI harness
cli_run("audacity", "project list") # call it via MCP, get JSON back
```

This is optional — only if you want to use the CLI-Anything ecosystem through MCP.

---

## Optional Pre-built Servers

These are examples generated by the methodology. Install only what you need:

```bash
pip install mcp-anything-blender     # 3D modeling & rendering
pip install mcp-anything-gimp        # Image editing
pip install mcp-anything-browser     # Web automation & scraping
pip install mcp-anything-libreoffice # Documents, spreadsheets, presentations
pip install mcp-anything-obs         # Streaming & recording
pip install mcp-anything-inkscape    # SVG vector graphics
pip install mcp-anything-godot       # Godot game engine
pip install mcp-anything-unity       # Unity game engine
pip install mcp-anything-clihub      # Bridge to 50+ CLI-Anything tools
```

<details>
<summary>Test results for pre-built servers</summary>

```
blender      152 tests ✅
gimp         164 tests ✅
browser      127 tests ✅
libreoffice  150 tests ✅
obs          106 tests ✅
inkscape     123 tests ✅
godot         71 tests ✅
unity         69 tests ✅
clihub       107 tests ✅
─────────────────────────
TOTAL       1069 tests ✅  0 failed
```

</details>

<details>
<summary>Add pre-built servers to your MCP config</summary>

**Claude Desktop** (`~/Library/Application Support/Claude/claude_desktop_config.json`):
```json
{
  "mcpServers": {
    "blender": { "command": "python", "args": ["-m", "mcp_anything.blender"] },
    "godot":   { "command": "python", "args": ["-m", "mcp_anything.godot"] }
  }
}
```

**OpenCode** (`~/.config/opencode/opencode.jsonc`):
```jsonc
{
  "mcp": {
    "blender": { "type": "local", "command": ["python", "-m", "mcp_anything.blender"] }
  }
}
```

See [docs/INSTALL.md](docs/INSTALL.md) for Cursor, Windsurf, VS Code, JetBrains, Zed, Neovim, and more.

</details>

---

## Supported Everywhere

The generator (`HARNESS.md` + slash commands) works with any AI that can read a file. The generated servers work with any MCP client.

| Platform | Generator | Generated Servers |
|----------|-----------|-------------------|
| OpenCode | `/mcp-anything` command | ✅ |
| Claude Desktop | Read HARNESS.md in context | ✅ |
| Cursor | Add HARNESS.md to context | ✅ |
| Windsurf | Add HARNESS.md to context | ✅ |
| VS Code + Continue.dev | Add HARNESS.md to context | ✅ |
| VS Code + Cline | Add HARNESS.md to context | ✅ |
| VS Code + GitHub Copilot | Add HARNESS.md to context | ✅ |
| JetBrains AI | Add HARNESS.md to context | ✅ |
| Zed | Add HARNESS.md to context | ✅ |
| Neovim | Add HARNESS.md to context | ✅ |
| Any MCP client | — | ✅ |

**Auto-installer** — detects your IDE and configures everything:
```bash
# macOS/Linux
curl -fsSL https://raw.githubusercontent.com/Zaymadkid/mcp-anything/master/install/install.sh | bash

# Windows
iex (iwr https://raw.githubusercontent.com/Zaymadkid/mcp-anything/master/install/install.ps1)
```

See [docs/INSTALL.md](docs/INSTALL.md) for complete per-platform instructions.

---

## Contributing

Want to add a pre-built server to the repo?

1. Read [`HARNESS.md`](HARNESS.md)
2. Generate the server (or have your AI do it with `/mcp-anything`)
3. Make sure 100+ tests pass
4. Submit a PR

See [CONTRIBUTING.md](CONTRIBUTING.md) for the full guide.

---

<div align="center">

**The generator is the product. The pre-built servers are just proof it works.**

*MCP-Anything · [GitHub](https://github.com/Zaymadkid/mcp-anything) · [docs/INSTALL.md](docs/INSTALL.md) · [HARNESS.md](HARNESS.md)*

</div>
