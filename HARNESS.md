# MCP-Anything: Making ALL Software MCP-Native

> **The universal harness methodology for wrapping any software as a FastMCP server — so AI agents can control it natively through the Model Context Protocol.**

---

## Table of Contents

1. [Introduction](#introduction)
2. [Core Concepts](#core-concepts)
3. [Phase 1: Software Analysis](#phase-1-software-analysis)
4. [Phase 2: MCP Server Architecture Design](#phase-2-mcp-server-architecture-design)
5. [Phase 3: Implementation](#phase-3-implementation)
6. [Phase 4: Test Planning](#phase-4-test-planning)
7. [Phase 5: Test Implementation](#phase-5-test-implementation)
8. [Phase 6: SKILL.md Generation](#phase-6-skillmd-generation)
9. [Phase 7: Publishing and Installation](#phase-7-publishing-and-installation)
10. [MCPState Base Class Reference](#mcpstate-base-class-reference)
11. [MCP Client Configuration](#mcp-client-configuration)
12. [Key Principles Reference](#key-principles-reference)
13. [Tool Design Patterns](#tool-design-patterns)
14. [Quick Reference Card](#quick-reference-card)

---

## Introduction

Every piece of software has an API — whether it's a Python library, a REST endpoint, a subprocess interface, or a GUI. MCP-Anything's mission is to expose that API as a **FastMCP server**: a set of typed, discoverable, stateful tools that any MCP-compatible AI agent can call directly.

### The Problem

AI agents today interact with software through:

- **Subprocess CLIs** — fragile, string-parsing heavy, no structured types
- **Custom integrations** — bespoke code per tool, not reusable
- **Screen scraping** — brittle, slow, loses all structured data
- **REST wrappers** — requires HTTP transport, auth complexity, latency

None of these are agent-native. Agents deserve a protocol — and that protocol is **MCP** (Model Context Protocol).

### The Vision

Agents should control any software the same way they call any other tool: with a typed function signature, a clear description, structured JSON output, and discoverable capabilities. No string parsing. No subprocess errors. No undocumented flags.

```
agent.call("scene_create", {"name": "Sunset", "engine": "CYCLES"})
# → {"id": "scene_001", "name": "Sunset", "engine": "CYCLES", "objects": []}
```

That's it. Every software, every operation, first-class MCP.

### Relationship to CLI-Anything

[CLI-Anything](https://github.com/HKUDS/CLI-Anything) wraps software as Python Click CLIs:

| Dimension | CLI-Anything | MCP-Anything |
|---|---|---|
| Transport | stdin/stdout text | MCP protocol (stdio or SSE) |
| Interface | Click commands | FastMCP tools |
| Discovery | `--help` | MCP tool list |
| Return type | Formatted text / JSON flag | Always structured dict |
| Agent access | Subprocess call | Native MCP call |
| State | Session singleton | MCPState with undo/redo |
| Package prefix | `cli-anything-<sw>` | `mcp-anything-<sw>` |
| Entry point | `<sw>` CLI | `python -m mcp_anything.<sw>.server` |

MCP-Anything adopts the same **7-phase methodology** as CLI-Anything but the output is a FastMCP server instead of a Click CLI. Everything an agent needs — tools, resources, prompts — lives in one server.

### What You Get

For every wrapped software, MCP-Anything produces:

1. A **FastMCP server** exposing all major operations as typed tools
2. **Resources** that expose current state as readable URIs
3. **Prompts** that guide agents through multi-step workflows
4. **State management** with full undo/redo support
5. A **pip-installable package** (`mcp-anything-<software>`)
6. A **SKILL.md** so any agent can discover and use it
7. **MCP client configs** for Claude Desktop, OpenCode, and others

---

## Core Concepts

Before diving into the phases, understand these foundational concepts:

### FastMCP

[FastMCP](https://github.com/jlowin/fastmcp) is the Pythonic, decorator-based MCP server framework:

```python
from fastmcp import FastMCP

mcp = FastMCP("MyServer", version="1.0.0")

@mcp.tool()
def do_something(x: int, y: str = "default") -> dict:
    """Tool description shown to agents."""
    return {"result": f"{y}: {x}"}

if __name__ == "__main__":
    mcp.run()  # stdio transport by default
```

### The Three MCP Primitives

| Primitive | Decorator | Purpose | Read/Write |
|---|---|---|---|
| **Tool** | `@mcp.tool()` | Perform actions, mutate state | Read-Write |
| **Resource** | `@mcp.resource("uri://path")` | Expose current state | Read-Only |
| **Prompt** | `@mcp.prompt()` | Guide multi-step workflows | Read-Only |

### MCPState

Every server has one global `_state: MCPState` instance. It holds the project/session data and provides undo/redo:

```python
_state = MCPState()

@mcp.tool()
def object_add(name: str) -> dict:
    _state.snapshot("add object")          # save undo checkpoint
    _state.project["objects"].append(...)  # mutate
    return {...}                           # return result dict
```

### Tool Naming Convention

Tools follow `{domain}_{verb}` snake_case:

- `scene_create`, `scene_open`, `scene_save`
- `object_add`, `object_move`, `object_delete`
- `material_assign`, `material_create`
- `render_start`, `render_cancel`, `render_status`
- `history_undo`, `history_redo`, `history_list`

---

## Phase 1: Software Analysis

**Goal:** Understand the target software well enough to design a complete MCP interface for it.

### 1.1 Study the Software

Before writing a single line of code, spend time with the software:

- Read its official documentation end-to-end
- Identify its **domain model** (what are the core objects/entities?)
- Identify its **operations** (what can you do to those objects?)
- Identify its **state model** (what persists between operations?)
- Find its Python API (preferred), REST API, or CLI interface
- Note any async or event-driven behavior
- Note file formats it reads/writes

### 1.2 Domain Model Mapping

Map the software's entities to MCP domains. Each domain becomes a group of related tools.

**Example: Blender**

| Domain | Entities | Operations |
|---|---|---|
| scene | Scene, World | create, open, save, close, info |
| object | Mesh, Light, Camera, Empty | add, select, move, rotate, scale, delete, list |
| material | Material, Shader | create, assign, set_property, delete |
| modifier | Array, Subsurf, Boolean | add, configure, apply, remove |
| render | RenderSettings, Output | configure, start, status, cancel |
| animation | Action, Keyframe | set_frame, insert_keyframe, bake |
| export | FBX, OBJ, GLTF | export |

**Example: Figma (via REST API)**

| Domain | Entities | Operations |
|---|---|---|
| file | FigmaFile | get, list, versions |
| frame | Frame, Component | list, get, create |
| node | Rectangle, Text, Vector | get, update, delete, create |
| comment | Comment | list, create, resolve |
| export | PNG, SVG, PDF | export_node |

### 1.3 Key Questions to Answer

For each domain, answer:

1. **What is the primary identifier?** (id, name, path, index?)
2. **What state needs to persist between tool calls?** (current scene, selected object, etc.)
3. **What operations are atomic?** (safe to snapshot before)
4. **What operations are long-running?** (need async/polling pattern)
5. **What errors are expected?** (not found, invalid params, permission denied)
6. **What is the Python import path?** (`import bpy`, `import blender_api`, etc.)

### 1.4 Write the SOP Document

Create `<SOFTWARE>.md` — the Standard Operating Procedure for using the software. This is what agents will read when they want to understand the software itself.

**Template:**

```markdown
# <Software> SOP — MCP-Anything Reference

## Overview
Brief description of the software and its purpose.

## Domain Model
- **<Domain>**: <description of entities and relationships>
- ...

## Key Concepts
- <concept>: <explanation>

## Common Workflows
1. <workflow name>: <steps>
2. ...

## Gotchas and Edge Cases
- <issue>: <workaround>

## API Reference Summary
- Python API: `import <module>`
- Key classes: `<Class>`, `<Class>`
- Key functions: `<func>()`, `<func>()`
```

### 1.5 Deliverables from Phase 1

- [ ] `<SOFTWARE>.md` — SOP document
- [ ] Domain table (domains → entities → operations)
- [ ] State model description (what MCPState._project contains)
- [ ] Python/REST API import plan

---

## Phase 2: MCP Server Architecture Design

**Goal:** Design the complete MCP interface before writing implementation code.

### 2.1 Tool Groups

Group tools by domain. Each group maps to a module in `core/`:

```
core/
├── scene.py        # scene_* tools
├── object.py       # object_* tools
├── material.py     # material_* tools
├── render.py       # render_* tools
├── animation.py    # animation_* tools
└── history.py      # history_undo, history_redo, history_list (always present)
```

### 2.2 Tool Inventory Table

Before writing code, create a complete tool inventory:

| Tool Name | Domain | Description | Parameters | Returns |
|---|---|---|---|---|
| `scene_create` | scene | Create new scene | `name`, `engine` | scene dict |
| `scene_open` | scene | Open scene from file | `path` | scene dict |
| `scene_save` | scene | Save current scene | `path?` | `{"saved": true, "path": str}` |
| `scene_info` | scene | Get scene metadata | — | scene dict |
| `object_add` | object | Add object to scene | `type`, `name?`, `location?` | object dict |
| `object_select` | object | Select object by name | `name` | object dict |
| `object_move` | object | Move selected object | `x`, `y`, `z` | object dict |
| `object_list` | object | List all objects | `type?` | list of object dicts |
| `history_undo` | history | Undo last operation | — | `{"undone": str}` |
| `history_redo` | history | Redo last undone operation | — | `{"redone": str}` |
| `history_list` | history | List undo/redo stack | — | `{"undo": [...], "redo": [...]}` |

**Every server must include `history_undo`, `history_redo`, `history_list`.**

### 2.3 Resource Design

Resources expose read-only state views as URIs. Use the pattern `{software}://{domain}/{identifier}`.

| Resource URI | Description | Returns |
|---|---|---|
| `blender://scene/current` | Current scene state | scene dict |
| `blender://objects/list` | All objects | list of object dicts |
| `blender://object/{name}` | Specific object | object dict |
| `blender://render/settings` | Render configuration | settings dict |
| `blender://history/stack` | Undo/redo state | `{"undo": [...], "redo": [...]}` |

**Parameterized resources** use URI templates:

```python
@mcp.resource("blender://object/{name}")
def get_object(name: str) -> dict:
    """Get a specific object by name."""
    ...
```

### 2.4 Prompt Design

Prompts guide agents through complex multi-step workflows. Design one prompt per major workflow:

| Prompt Name | Workflow | Parameters |
|---|---|---|
| `render_workflow` | Full render pipeline | `output_path`, `engine?` |
| `asset_import_workflow` | Import and configure an asset | `file_path`, `material?` |
| `animation_bake_workflow` | Bake animation to keyframes | `start_frame`, `end_frame` |

Prompts return strings (Markdown) — not tool calls. They describe what to do step by step.

### 2.5 State Model

Define what `MCPState._project` looks like for your software. Document this as a JSON schema:

```python
# Example: Blender state model
_project = {
    "name": str,           # scene name
    "path": str | None,    # file path
    "engine": str,         # render engine
    "objects": [           # list of scene objects
        {
            "id": str,
            "name": str,
            "type": str,   # MESH | LIGHT | CAMERA | EMPTY
            "location": [float, float, float],
            "rotation": [float, float, float],
            "scale": [float, float, float],
        }
    ],
    "materials": [...],
    "render": {
        "resolution_x": int,
        "resolution_y": int,
        "samples": int,
        "output_path": str,
    },
    "active_object": str | None,  # name of selected object
}
```

### 2.6 Error Handling Conventions

All tools follow this error pattern — **never raise exceptions from tools**:

```python
@mcp.tool()
def object_select(name: str) -> dict:
    obj = _state.project.get("objects", [])
    match = next((o for o in obj if o["name"] == name), None)
    if match is None:
        return {"error": f"Object '{name}' not found", "available": [o["name"] for o in obj]}
    _state.project["active_object"] = name
    return {"selected": match}
```

Return dict conventions:

| Situation | Return |
|---|---|
| Success | Domain-specific dict with result data |
| Not found | `{"error": "...", "available": [...]}` |
| Invalid params | `{"error": "...", "expected": "..."}` |
| Operation pending | `{"status": "pending", "job_id": "..."}` |
| Long-running result | `{"status": "complete", "result": {...}}` |

### 2.7 Deliverables from Phase 2

- [ ] Tool inventory table (complete list of all tools)
- [ ] Resource URI list
- [ ] Prompt list with descriptions
- [ ] State model JSON schema
- [ ] Error convention documented

---

## Phase 3: Implementation

**Goal:** Implement the complete MCP server.

### 3.1 File Structure

```
<software>/
└── agent-harness/
    ├── <SOFTWARE>.md              # SOP from Phase 1
    ├── README.md                  # Installation and usage
    ├── setup.py                   # pip packaging
    ├── pyproject.toml             # build config
    ├── mcp-config.json            # MCP client config snippet
    └── mcp_anything/
        └── <software>/
            ├── __init__.py        # version, exports
            ├── __main__.py        # `python -m mcp_anything.<sw>` entry
            ├── server.py          # FastMCP server definition and tool registration
            ├── state.py           # MCPState subclass for this software
            ├── core/
            │   ├── __init__.py
            │   ├── scene.py       # scene_* tool implementations
            │   ├── object.py      # object_* tool implementations
            │   ├── material.py    # material_* tool implementations
            │   ├── render.py      # render_* tool implementations
            │   └── history.py     # history_undo/redo/list
            └── tests/
                ├── __init__.py
                ├── conftest.py    # shared fixtures
                ├── test_tools.py  # unit tests per tool
                └── test_e2e.py    # end-to-end workflow tests
```

> **Note on namespace packaging:** The `mcp_anything/` directory itself has **no `__init__.py`** (PEP 420 namespace package), allowing multiple `mcp-anything-*` packages to coexist under the same `mcp_anything.*` namespace. Each software subdirectory (`mcp_anything/<software>/`) has its own `__init__.py`.

### 3.2 server.py — The Main Server File

```python
"""
mcp_anything.<software>.server
──────────────────────────────
FastMCP server for <Software>. Exposes all <Software> operations as typed MCP tools.

Run:
    python -m mcp_anything.<software>.server
    python -m mcp_anything.<software>   # same via __main__.py
"""

from fastmcp import FastMCP
from typing import Annotated, Optional
from pydantic import Field

from .state import <Software>State
from .core import scene, object as obj, material, render, history

# ── Server init ──────────────────────────────────────────────────────────────

mcp = FastMCP(
    "<Software>",
    version="1.0.0",
    description="MCP server for <Software>. Control scenes, objects, materials, and rendering through typed tools.",
)

# ── Global state ─────────────────────────────────────────────────────────────

_state = <Software>State()

# ── Tool registration ─────────────────────────────────────────────────────────
# Each domain module exposes a register(mcp, state) function.

scene.register(mcp, _state)
obj.register(mcp, _state)
material.register(mcp, _state)
render.register(mcp, _state)
history.register(mcp, _state)

# ── Resources ─────────────────────────────────────────────────────────────────

@mcp.resource("<software>://scene/current")
def get_current_scene() -> dict:
    """Read-only view of the current scene state."""
    return _state.project

@mcp.resource("<software>://objects/list")
def get_objects_list() -> list:
    """All objects in the current scene."""
    return _state.project.get("objects", [])

@mcp.resource("<software>://object/{name}")
def get_object_by_name(name: str) -> dict:
    """Get a specific object by name."""
    objects = _state.project.get("objects", [])
    match = next((o for o in objects if o["name"] == name), None)
    if match is None:
        return {"error": f"Object '{name}' not found"}
    return match

@mcp.resource("<software>://history/stack")
def get_history() -> dict:
    """Current undo/redo stack."""
    return {
        "undo": [e["desc"] for e in _state._undo_stack],
        "redo": [e["desc"] for e in _state._redo_stack],
    }

# ── Prompts ───────────────────────────────────────────────────────────────────

@mcp.prompt()
def render_workflow(
    output_path: str,
    engine: str = "CYCLES",
    samples: int = 128,
) -> str:
    """Guide the agent through a complete render workflow."""
    return f"""
# Render Workflow

Follow these steps to render the current scene:

1. **Configure render settings** using `render_configure`:
   - `engine`: "{engine}"
   - `samples`: {samples}
   - `output_path`: "{output_path}"

2. **Verify scene is ready** using `scene_info`:
   - Check that at least one camera exists
   - Check that at least one light exists

3. **Start the render** using `render_start`:
   - This returns a `job_id` immediately

4. **Poll for completion** using `render_status` with the `job_id`:
   - Poll every 5 seconds until `status == "complete"`

5. **Report the result** — tell the user where the file was saved.

If any step fails, check the `error` field in the returned dict and correct the issue before proceeding.
""".strip()

@mcp.prompt()
def scene_setup_workflow(scene_name: str = "untitled") -> str:
    """Guide the agent through setting up a new scene from scratch."""
    return f"""
# New Scene Setup Workflow

Steps to create and configure a new scene called "{scene_name}":

1. `scene_create` with `name="{scene_name}"`
2. `object_add` with `type="CAMERA"` — add a camera
3. `object_move` to position the camera (e.g., x=7, y=-6, z=5)
4. `object_add` with `type="LIGHT"` — add a key light
5. `object_add` with `type="MESH"`, `subtype="CUBE"` — add your first mesh
6. `scene_save` to persist the scene

From here, add more objects, materials, and configure rendering as needed.
""".strip()

# ── Entry point ───────────────────────────────────────────────────────────────

if __name__ == "__main__":
    mcp.run()
```

### 3.3 state.py — State Management

```python
"""
mcp_anything.<software>.state
──────────────────────────────
MCPState subclass for <Software>.
"""

import copy
from typing import Any
from .._base.state import MCPState  # or inline MCPState if no base package


class <Software>State(MCPState):
    """
    Manages the in-memory project state for <Software>.

    _project schema:
    {
        "name": str,
        "path": str | None,
        "engine": str,
        "objects": [...],
        "materials": [...],
        "render": {...},
        "active_object": str | None,
    }
    """

    def __init__(self):
        super().__init__()
        self.reset()

    def reset(self):
        """Reset to a fresh empty project."""
        self._project = {
            "name": "untitled",
            "path": None,
            "engine": "CYCLES",
            "objects": [],
            "materials": [],
            "render": {
                "resolution_x": 1920,
                "resolution_y": 1080,
                "samples": 128,
                "output_path": "/tmp/render/output.png",
            },
            "active_object": None,
        }
        self._project_path = None
        self._undo_stack = []
        self._redo_stack = []
        self._modified = False

    def get_object(self, name: str) -> dict | None:
        """Convenience: get object by name."""
        return next(
            (o for o in self._project.get("objects", []) if o["name"] == name),
            None,
        )

    def get_material(self, name: str) -> dict | None:
        """Convenience: get material by name."""
        return next(
            (m for m in self._project.get("materials", []) if m["name"] == name),
            None,
        )
```

### 3.4 core/scene.py — Domain Module Pattern

Each domain module follows this pattern: a `register(mcp, state)` function that attaches tools to the server.

```python
"""
mcp_anything.<software>.core.scene
────────────────────────────────────
Scene-level tools: create, open, save, close, info.
"""

import json
import uuid
from pathlib import Path
from typing import Annotated, Optional
from pydantic import Field
from fastmcp import FastMCP


def register(mcp: FastMCP, state) -> None:
    """Register all scene_* tools on the given FastMCP server."""

    @mcp.tool()
    def scene_create(
        name: Annotated[str, Field(description="Scene name")] = "untitled",
        engine: Annotated[
            str,
            Field(description="Render engine: CYCLES | EEVEE | WORKBENCH"),
        ] = "CYCLES",
    ) -> dict:
        """
        Create a new empty scene. Replaces any current scene in memory.
        Adds a default camera and world light automatically.
        Returns the new scene info dict.
        """
        if engine not in ("CYCLES", "EEVEE", "WORKBENCH"):
            return {
                "error": f"Unknown engine '{engine}'",
                "expected": "CYCLES | EEVEE | WORKBENCH",
            }

        state.snapshot("create scene")
        state.reset()
        state.project["name"] = name
        state.project["engine"] = engine

        return {
            "created": True,
            "name": name,
            "engine": engine,
            "objects": 0,
        }

    @mcp.tool()
    def scene_open(
        path: Annotated[str, Field(description="Absolute path to scene file (.blend, .json, etc.)")],
    ) -> dict:
        """
        Open a scene file from disk. Loads it into memory and makes it the current scene.
        Returns the scene info dict on success.
        """
        p = Path(path)
        if not p.exists():
            return {"error": f"File not found: {path}"}
        if not p.is_file():
            return {"error": f"Not a file: {path}"}

        state.snapshot("open scene")
        try:
            with open(p) as f:
                data = json.load(f)
            state.set_project(data, path=str(p))
            return {
                "opened": True,
                "path": str(p),
                "name": data.get("name", p.stem),
                "objects": len(data.get("objects", [])),
            }
        except json.JSONDecodeError as e:
            return {"error": f"Failed to parse scene file: {e}"}
        except Exception as e:
            return {"error": str(e)}

    @mcp.tool()
    def scene_save(
        path: Annotated[
            Optional[str],
            Field(description="Save path. Omit to save to current path."),
        ] = None,
    ) -> dict:
        """
        Save the current scene to disk. If path is omitted, saves to the path it was opened from.
        Returns {"saved": true, "path": "<path>"} on success.
        """
        save_path = path or state._project_path
        if save_path is None:
            return {"error": "No save path — provide a path or open a file first"}

        p = Path(save_path)
        p.parent.mkdir(parents=True, exist_ok=True)

        try:
            with open(p, "w") as f:
                json.dump(state.project, f, indent=2)
            state._project_path = str(p)
            state._modified = False
            return {"saved": True, "path": str(p)}
        except Exception as e:
            return {"error": str(e)}

    @mcp.tool()
    def scene_info() -> dict:
        """
        Return metadata about the current scene: name, path, object count, render settings.
        Does not modify state.
        """
        proj = state.project
        return {
            "name": proj.get("name", "untitled"),
            "path": state._project_path,
            "engine": proj.get("engine", "CYCLES"),
            "objects": len(proj.get("objects", [])),
            "materials": len(proj.get("materials", [])),
            "modified": state._modified,
            "render": proj.get("render", {}),
            "active_object": proj.get("active_object"),
        }

    @mcp.tool()
    def scene_close() -> dict:
        """
        Close the current scene, clearing it from memory.
        Warns if there are unsaved changes.
        """
        modified = state._modified
        state.reset()
        return {
            "closed": True,
            "had_unsaved_changes": modified,
        }
```

### 3.5 core/history.py — Undo/Redo Tools

Every server includes these. No exceptions.

```python
"""
mcp_anything.<software>.core.history
──────────────────────────────────────
Undo/redo/history tools — required in every MCP-Anything server.
"""

from fastmcp import FastMCP


def register(mcp: FastMCP, state) -> None:

    @mcp.tool()
    def history_undo() -> dict:
        """
        Undo the last operation. Returns the description of what was undone.
        Returns an error dict if there is nothing to undo.
        """
        try:
            desc = state.undo()
            return {
                "undone": desc,
                "remaining_undo": len(state._undo_stack),
            }
        except RuntimeError as e:
            return {"error": str(e)}

    @mcp.tool()
    def history_redo() -> dict:
        """
        Redo the last undone operation. Returns the description of what was redone.
        Returns an error dict if there is nothing to redo.
        """
        try:
            desc = state.redo()
            return {
                "redone": desc,
                "remaining_redo": len(state._redo_stack),
            }
        except RuntimeError as e:
            return {"error": str(e)}

    @mcp.tool()
    def history_list() -> dict:
        """
        List the current undo and redo stacks.
        Returns {"undo": [list of descriptions], "redo": [list of descriptions]}.
        """
        return {
            "undo": [e["desc"] for e in reversed(state._undo_stack)],
            "redo": [e["desc"] for e in reversed(state._redo_stack)],
        }
```

### 3.6 setup.py

```python
from setuptools import setup, find_namespace_packages

setup(
    name="mcp-anything-<software>",
    version="1.0.0",
    description="MCP server harness for <Software>",
    long_description=open("README.md").read(),
    long_description_content_type="text/markdown",
    author="MCP-Anything Contributors",
    python_requires=">=3.11",
    packages=find_namespace_packages(include=["mcp_anything.*"]),
    install_requires=[
        "fastmcp>=0.9.0",
        "pydantic>=2.0",
        # add software-specific deps here
    ],
    extras_require={
        "dev": ["pytest", "pytest-asyncio"],
    },
    entry_points={
        "console_scripts": [
            "mcp-<software>=mcp_anything.<software>.server:mcp.run",
        ],
    },
)
```

### 3.7 pyproject.toml

```toml
[build-system]
requires = ["setuptools>=68", "wheel"]
build-backend = "setuptools.backends.legacy:build"

[project]
name = "mcp-anything-<software>"
version = "1.0.0"
description = "MCP server harness for <Software>"
requires-python = ">=3.11"
dependencies = [
    "fastmcp>=0.9.0",
    "pydantic>=2.0",
]

[project.optional-dependencies]
dev = ["pytest", "pytest-asyncio"]

[project.scripts]
mcp-<software> = "mcp_anything.<software>.server:main"

[tool.pytest.ini_options]
asyncio_mode = "auto"
```

### 3.8 `__main__.py`

```python
"""Allow running as: python -m mcp_anything.<software>"""
from .server import mcp

mcp.run()
```

### 3.9 mcp-config.json

Ship this file alongside the package so users can paste it directly:

```json
{
  "_comment": "Paste the 'mcpServers' block into your MCP client config.",
  "mcpServers": {
    "<software>": {
      "command": "python",
      "args": ["-m", "mcp_anything.<software>.server"],
      "env": {}
    }
  }
}
```

---

## Phase 4: Test Planning

**Goal:** Design a complete test strategy before writing test code.

### 4.1 Test Levels

| Level | File | What it tests |
|---|---|---|
| Unit | `test_tools.py` | Each tool in isolation, with mocked state |
| Integration | `test_workflows.py` | Multi-step tool sequences |
| E2E | `test_e2e.py` | Full server via FastMCP Client |
| Resource | `test_resources.py` | Resource URIs return correct data |

### 4.2 Coverage Requirements

Every tool must have tests for:

1. **Happy path** — valid inputs, expected output
2. **Error path** — invalid/missing inputs, correct error dict returned
3. **State mutation** — state is correctly modified after the tool runs
4. **Undo checkpoint** — `history_undo()` can reverse the operation

Every resource must have tests for:

1. **Content matches state** — resource returns what state contains
2. **Empty state** — resource handles empty/default state gracefully

### 4.3 Test Design Table

| Tool | Happy Path Inputs | Expected Output Keys | Error Case |
|---|---|---|---|
| `scene_create` | `name="test", engine="CYCLES"` | `created, name, engine, objects` | `engine="INVALID"` |
| `scene_open` | valid temp file path | `opened, path, name, objects` | nonexistent path |
| `scene_save` | `path="/tmp/test.json"` | `saved, path` | no path + no current path |
| `object_add` | `type="MESH"` | `id, name, type, location` | `type="INVALID"` |
| `history_undo` | (after mutation) | `undone, remaining_undo` | nothing to undo |
| `history_redo` | (after undo) | `redone, remaining_redo` | nothing to redo |

### 4.4 Workflow Test Scenarios

Design these multi-step scenarios before implementation:

1. **Create → Add Objects → Save → Reload** — basic persistence round-trip
2. **Mutate → Undo → Verify Reverted** — undo correctness
3. **Multi-undo / Redo sequence** — stack integrity
4. **Error recovery** — bad tool call doesn't corrupt state
5. **Full render workflow** — scene → configure → render → poll

---

## Phase 5: Test Implementation

**Goal:** Implement all tests using FastMCP's async test client.

### 5.1 conftest.py — Shared Fixtures

```python
"""Shared test fixtures for mcp_anything.<software> tests."""

import json
import pytest
import pytest_asyncio
from pathlib import Path
from fastmcp import Client

from mcp_anything.<software>.server import mcp
from mcp_anything.<software>.state import <Software>State


@pytest_asyncio.fixture
async def client():
    """Async FastMCP client connected to the test server."""
    async with Client(mcp) as c:
        yield c


@pytest.fixture(autouse=True)
def reset_state():
    """Reset global state before each test to ensure isolation."""
    # Import the module-level state and reset it
    import mcp_anything.<software>.server as srv
    srv._state.reset()
    yield
    # (cleanup if needed)


@pytest.fixture
def tmp_scene_file(tmp_path):
    """Create a temporary scene JSON file for testing scene_open."""
    data = {
        "name": "temp_test_scene",
        "engine": "EEVEE",
        "objects": [{"id": "obj_001", "name": "Cube", "type": "MESH"}],
        "materials": [],
        "render": {"resolution_x": 1920, "resolution_y": 1080, "samples": 64},
        "active_object": None,
    }
    p = tmp_path / "test_scene.json"
    p.write_text(json.dumps(data))
    return str(p)
```

### 5.2 test_tools.py — Unit Tests per Tool

```python
"""Unit tests for each tool in the <Software> MCP server."""

import json
import pytest
import pytest_asyncio
from fastmcp import Client
from mcp_anything.<software>.server import mcp


async def call(client, tool_name: str, args: dict = None) -> dict:
    """Helper: call a tool and parse JSON result."""
    result = await client.call_tool(tool_name, args or {})
    assert result, f"Tool {tool_name} returned empty result"
    text = result[0].text
    return json.loads(text)


# ── scene_create ─────────────────────────────────────────────────────────────

class TestSceneCreate:
    @pytest.mark.asyncio
    async def test_happy_path(self, client):
        data = await call(client, "scene_create", {"name": "TestScene", "engine": "CYCLES"})
        assert data["created"] is True
        assert data["name"] == "TestScene"
        assert data["engine"] == "CYCLES"
        assert data["objects"] == 0

    @pytest.mark.asyncio
    async def test_default_params(self, client):
        data = await call(client, "scene_create", {})
        assert data["created"] is True
        assert data["name"] == "untitled"
        assert data["engine"] == "CYCLES"

    @pytest.mark.asyncio
    async def test_invalid_engine(self, client):
        data = await call(client, "scene_create", {"engine": "INVALID"})
        assert "error" in data
        assert "INVALID" in data["error"]

    @pytest.mark.asyncio
    async def test_undo_after_create(self, client):
        await call(client, "scene_create", {"name": "Before"})
        await call(client, "scene_create", {"name": "After"})
        undo_result = await call(client, "history_undo")
        assert "undone" in undo_result
        # State should be restored to "Before" scene
        info = await call(client, "scene_info")
        assert info["name"] == "Before"


# ── scene_open ────────────────────────────────────────────────────────────────

class TestSceneOpen:
    @pytest.mark.asyncio
    async def test_happy_path(self, client, tmp_scene_file):
        data = await call(client, "scene_open", {"path": tmp_scene_file})
        assert data["opened"] is True
        assert data["name"] == "temp_test_scene"
        assert data["objects"] == 1

    @pytest.mark.asyncio
    async def test_file_not_found(self, client):
        data = await call(client, "scene_open", {"path": "/nonexistent/path.json"})
        assert "error" in data
        assert "not found" in data["error"].lower()


# ── history tools ─────────────────────────────────────────────────────────────

class TestHistory:
    @pytest.mark.asyncio
    async def test_undo_empty_stack(self, client):
        data = await call(client, "history_undo")
        assert "error" in data

    @pytest.mark.asyncio
    async def test_redo_empty_stack(self, client):
        data = await call(client, "history_redo")
        assert "error" in data

    @pytest.mark.asyncio
    async def test_undo_redo_cycle(self, client):
        # Create two scenes
        await call(client, "scene_create", {"name": "Scene1"})
        await call(client, "scene_create", {"name": "Scene2"})

        # Undo back to Scene1
        undo1 = await call(client, "history_undo")
        assert "undone" in undo1
        info = await call(client, "scene_info")
        assert info["name"] == "Scene1"

        # Redo to Scene2
        redo1 = await call(client, "history_redo")
        assert "redone" in redo1
        info = await call(client, "scene_info")
        assert info["name"] == "Scene2"

    @pytest.mark.asyncio
    async def test_history_list(self, client):
        await call(client, "scene_create", {"name": "A"})
        await call(client, "scene_create", {"name": "B"})
        hist = await call(client, "history_list")
        assert isinstance(hist["undo"], list)
        assert isinstance(hist["redo"], list)
        assert len(hist["undo"]) >= 1
```

### 5.3 test_e2e.py — Workflow Tests

```python
"""End-to-end workflow tests for <Software> MCP server."""

import json
import pytest
from fastmcp import Client
from mcp_anything.<software>.server import mcp


async def call(client, tool_name: str, args: dict = None) -> dict:
    result = await client.call_tool(tool_name, args or {})
    return json.loads(result[0].text)


class TestFullWorkflow:
    @pytest.mark.asyncio
    async def test_create_add_save_reload(self, client, tmp_path):
        """Scene survives a save/reload round-trip."""
        save_path = str(tmp_path / "round_trip.json")

        # Create scene
        await call(client, "scene_create", {"name": "RoundTrip"})

        # Add an object
        obj = await call(client, "object_add", {"type": "MESH", "name": "Cube"})
        assert "id" in obj

        # Save
        saved = await call(client, "scene_save", {"path": save_path})
        assert saved["saved"] is True

        # Close and reopen
        await call(client, "scene_close")
        opened = await call(client, "scene_open", {"path": save_path})
        assert opened["name"] == "RoundTrip"
        assert opened["objects"] == 1

    @pytest.mark.asyncio
    async def test_undo_chain_integrity(self, client):
        """Multiple undos correctly traverse history."""
        states = []
        for name in ["Alpha", "Beta", "Gamma"]:
            await call(client, "scene_create", {"name": name})
            states.append(name)

        # Undo all the way back
        for expected in reversed(states[:-1]):
            await call(client, "history_undo")
            info = await call(client, "scene_info")
            assert info["name"] == expected

    @pytest.mark.asyncio
    async def test_error_does_not_corrupt_state(self, client):
        """A failed tool call leaves state intact."""
        await call(client, "scene_create", {"name": "SafeScene"})

        # Bad call
        err = await call(client, "object_add", {"type": "INVALID_TYPE"})
        assert "error" in err

        # State still intact
        info = await call(client, "scene_info")
        assert info["name"] == "SafeScene"
```

### 5.4 Running Tests

```bash
# Install in development mode
pip install -e ".[dev]"

# Run all tests
pytest mcp_anything/<software>/tests/ -v

# Run with coverage
pytest mcp_anything/<software>/tests/ --cov=mcp_anything.<software> --cov-report=term-missing

# Run only unit tests
pytest mcp_anything/<software>/tests/test_tools.py -v

# Run only E2E tests
pytest mcp_anything/<software>/tests/test_e2e.py -v
```

---

## Phase 6: SKILL.md Generation

**Goal:** Generate a discoverable SKILL.md so any AI agent can find and use this MCP server.

### 6.1 SKILL.md Location

Place the SKILL.md at:

```
skills/
└── mcp-anything-<software>/
    └── SKILL.md
```

This file is loaded by agents via the skill tool or opencode's skill discovery.

### 6.2 SKILL.md Template

```markdown
# <Software> MCP Server — Agent Skill

## Overview

This skill gives you full control over <Software> through the MCP protocol.
You can create/open/save scenes, add and manipulate objects, configure rendering,
and run complete workflows — all through typed MCP tools.

## Installation

```bash
pip install mcp-anything-<software>
```

## MCP Client Configuration

### Claude Desktop

Add to `~/Library/Application Support/Claude/claude_desktop_config.json`:

```json
{
  "mcpServers": {
    "<software>": {
      "command": "python",
      "args": ["-m", "mcp_anything.<software>.server"]
    }
  }
}
```

### OpenCode

Add to `~/.config/opencode/config.json`:

```json
{
  "mcp": {
    "<software>": {
      "type": "local",
      "command": ["python", "-m", "mcp_anything.<software>.server"]
    }
  }
}
```

## Available Tools

### Scene Management

| Tool | Description |
|---|---|
| `scene_create` | Create a new empty scene |
| `scene_open` | Open a scene file from disk |
| `scene_save` | Save the current scene |
| `scene_info` | Get current scene metadata |
| `scene_close` | Close the current scene |

### Object Management

| Tool | Description |
|---|---|
| `object_add` | Add a new object to the scene |
| `object_select` | Select an object by name |
| `object_move` | Move the active object |
| `object_rotate` | Rotate the active object |
| `object_scale` | Scale the active object |
| `object_delete` | Delete an object |
| `object_list` | List all objects (optionally filtered by type) |

### History

| Tool | Description |
|---|---|
| `history_undo` | Undo the last operation |
| `history_redo` | Redo the last undone operation |
| `history_list` | List the undo/redo stack |

## Available Resources

| URI | Description |
|---|---|
| `<software>://scene/current` | Current scene state |
| `<software>://objects/list` | All objects in scene |
| `<software>://object/{name}` | Specific object by name |
| `<software>://history/stack` | Undo/redo stack state |

## Available Prompts

| Prompt | Description |
|---|---|
| `render_workflow` | Guide through a complete render pipeline |
| `scene_setup_workflow` | Guide through setting up a new scene |

## Common Patterns

### Pattern 1: Create and populate a scene

```
scene_create(name="MyScene", engine="CYCLES")
object_add(type="CAMERA", name="Camera")
object_add(type="LIGHT", name="Sun")
object_add(type="MESH", subtype="CUBE", name="Cube")
scene_save(path="/tmp/my_scene.json")
```

### Pattern 2: Undo a mistake

```
# After any operation you want to reverse:
history_undo()
# Check state:
scene_info()
```

### Pattern 3: Full render workflow

```
# Use the guided prompt:
render_workflow(output_path="/tmp/renders/frame_001.png", engine="CYCLES")
# Then follow the instructions in the prompt response.
```

## Important Notes

- All tools return a `dict`. Check for `"error"` key on failures.
- `history_undo()` / `history_redo()` work after every state-mutating tool.
- Resources are read-only. Use tools to mutate state.
- Run the server with: `python -m mcp_anything.<software>.server`
```

### 6.3 Auto-generating SKILL.md

You can generate the tool table automatically from the running server:

```python
"""Generate SKILL.md tool table from running MCP server."""
import asyncio
import json
from fastmcp import Client
from mcp_anything.<software>.server import mcp

async def generate_skill_table():
    async with Client(mcp) as client:
        tools = await client.list_tools()
        print("| Tool | Description |")
        print("|---|---|")
        for tool in tools:
            print(f"| `{tool.name}` | {tool.description.splitlines()[0]} |")

asyncio.run(generate_skill_table())
```

---

## Phase 7: Publishing and Installation

**Goal:** Make the package installable via pip and discoverable by the community.

### 7.1 Package Naming

| Component | Pattern | Example |
|---|---|---|
| PyPI package | `mcp-anything-<software>` | `mcp-anything-blender` |
| Python namespace | `mcp_anything.<software>` | `mcp_anything.blender` |
| Import path | `from mcp_anything.<software>.server import mcp` | — |
| CLI entry | `mcp-<software>` | `mcp-blender` |
| Server module | `python -m mcp_anything.<software>.server` | — |

### 7.2 Namespace Package Setup

The `mcp_anything/` directory must **not** have an `__init__.py`. This is a PEP 420 namespace package that allows multiple `mcp-anything-*` packages to install into the same `mcp_anything.*` namespace without conflicts.

```
mcp_anything/           ← NO __init__.py here
└── blender/
    ├── __init__.py     ← __init__.py here
    ├── server.py
    └── ...
mcp_anything/           ← same namespace, different package
└── figma/
    ├── __init__.py
    └── ...
```

### 7.3 Building and Publishing

```bash
# Install build tools
pip install build twine

# Build distribution
python -m build

# Upload to PyPI (test first)
twine upload --repository testpypi dist/*

# Upload to PyPI (production)
twine upload dist/*
```

### 7.4 User Installation

```bash
# Install from PyPI
pip install mcp-anything-<software>

# Or install from source (development)
git clone https://github.com/mcp-anything/<software>
cd <software>/agent-harness
pip install -e ".[dev]"

# Verify installation
python -c "from mcp_anything.<software>.server import mcp; print(mcp.name)"

# Run the server (for testing)
python -m mcp_anything.<software>.server
```

### 7.5 MCP-Hub Registry

Register the package in the MCP-Hub community registry by opening a PR to the registry repo adding:

```json
{
  "name": "mcp-anything-<software>",
  "description": "MCP server for <Software>",
  "pypi": "mcp-anything-<software>",
  "github": "https://github.com/mcp-anything/<software>",
  "command": "python -m mcp_anything.<software>.server",
  "categories": ["<software-category>"],
  "tools_count": <n>
}
```

### 7.6 README.md Template

```markdown
# mcp-anything-<software>

FastMCP server for **<Software>** — control <Software> from any MCP-compatible AI agent.

## Install

```bash
pip install mcp-anything-<software>
```

## Configure

Add to your MCP client config (Claude Desktop, OpenCode, etc.):

```json
{
  "mcpServers": {
    "<software>": {
      "command": "python",
      "args": ["-m", "mcp_anything.<software>.server"]
    }
  }
}
```

## Tools

| Category | Tools |
|---|---|
| Scene | `scene_create`, `scene_open`, `scene_save`, `scene_info`, `scene_close` |
| Objects | `object_add`, `object_select`, `object_move`, `object_delete`, `object_list` |
| History | `history_undo`, `history_redo`, `history_list` |

## Resources

- `<software>://scene/current` — current scene state
- `<software>://objects/list` — all objects
- `<software>://history/stack` — undo/redo stack

## Dev

```bash
pip install -e ".[dev]"
pytest mcp_anything/<software>/tests/ -v
```
```

---

## MCPState Base Class Reference

This is the full implementation of the `MCPState` base class. Include this in `mcp_anything/_base/state.py` or inline it in each software package's `state.py`.

```python
"""
mcp_anything._base.state
──────────────────────────
Base state manager for all MCP-Anything servers.

Provides:
- In-memory project dict (_project)
- Undo/redo stack (deep-copy based, up to 50 checkpoints)
- Persistence helpers (set_project, project_path, modified)
- Subclass this for each software's specific state model.
"""

import copy
from typing import Any


class MCPState:
    """
    Base class for MCP server state management.

    Subclass this for each wrapped software and:
    1. Override __init__ to set the initial _project shape.
    2. Add software-specific helper methods (get_object, get_material, etc.).
    3. Call self.snapshot("description") before any mutation.
    4. Access self._project directly for reads and writes.
    """

    def __init__(self):
        self._project: dict = {}
        self._project_path: str | None = None
        self._undo_stack: list[dict] = []
        self._redo_stack: list[dict] = []
        self._modified: bool = False

    # ── Undo / Redo ─────────────────────────────────────────────────────────

    def snapshot(self, description: str = "") -> None:
        """
        Save a deep copy of the current project to the undo stack.
        Call this BEFORE mutating _project in any tool.

        Keeps at most 50 checkpoints (oldest dropped on overflow).
        Clears the redo stack (new branch of history).
        """
        self._undo_stack.append({
            "desc": description,
            "data": copy.deepcopy(self._project),
        })
        if len(self._undo_stack) > 50:
            self._undo_stack.pop(0)
        self._redo_stack.clear()
        self._modified = True

    def undo(self) -> str:
        """
        Restore the previous snapshot. Returns the description of what was undone.
        Raises RuntimeError if nothing to undo.
        """
        if not self._undo_stack:
            raise RuntimeError("Nothing to undo")
        entry = self._undo_stack.pop()
        self._redo_stack.append({
            "desc": entry["desc"],
            "data": copy.deepcopy(self._project),
        })
        self._project = entry["data"]
        self._modified = True
        return entry["desc"]

    def redo(self) -> str:
        """
        Re-apply the last undone snapshot. Returns the description of what was redone.
        Raises RuntimeError if nothing to redo.
        """
        if not self._redo_stack:
            raise RuntimeError("Nothing to redo")
        entry = self._redo_stack.pop()
        self._undo_stack.append({
            "desc": entry["desc"],
            "data": copy.deepcopy(self._project),
        })
        self._project = entry["data"]
        self._modified = True
        return entry["desc"]

    # ── Project access ───────────────────────────────────────────────────────

    @property
    def project(self) -> dict:
        """Direct access to the current project dict."""
        return self._project

    def set_project(self, data: dict, path: str | None = None) -> None:
        """
        Replace the entire project dict (e.g., after loading from disk).
        Resets modified flag and sets the current path.
        """
        self._project = data
        self._project_path = path
        self._modified = False

    @property
    def project_path(self) -> str | None:
        """The file path the project was loaded from / last saved to."""
        return self._project_path

    @property
    def modified(self) -> bool:
        """True if there are unsaved changes since last save/load."""
        return self._modified

    def mark_saved(self, path: str) -> None:
        """Call after successfully writing to disk."""
        self._project_path = path
        self._modified = False

    # ── Utilities ────────────────────────────────────────────────────────────

    def reset(self) -> None:
        """
        Reset to empty state. Override in subclass to define the initial project shape.
        """
        self._project = {}
        self._project_path = None
        self._undo_stack = []
        self._redo_stack = []
        self._modified = False

    def to_dict(self) -> dict:
        """Serialize state metadata (not the full project) for diagnostics."""
        return {
            "project_path": self._project_path,
            "modified": self._modified,
            "undo_depth": len(self._undo_stack),
            "redo_depth": len(self._redo_stack),
        }
```

---

## MCP Client Configuration

### Claude Desktop

Add to `~/Library/Application Support/Claude/claude_desktop_config.json` (macOS) or
`%APPDATA%\Claude\claude_desktop_config.json` (Windows):

```json
{
  "mcpServers": {
    "blender": {
      "command": "python",
      "args": ["-m", "mcp_anything.blender.server"],
      "env": {}
    }
  }
}
```

With a virtual environment:

```json
{
  "mcpServers": {
    "blender": {
      "command": "/path/to/venv/bin/python",
      "args": ["-m", "mcp_anything.blender.server"]
    }
  }
}
```

### OpenCode

Add to `~/.config/opencode/config.json`:

```json
{
  "mcp": {
    "blender": {
      "type": "local",
      "command": ["python", "-m", "mcp_anything.blender.server"]
    }
  }
}
```

### Cursor

Add to `.cursor/mcp.json` in your project or `~/.cursor/mcp.json` globally:

```json
{
  "mcpServers": {
    "blender": {
      "command": "python",
      "args": ["-m", "mcp_anything.blender.server"]
    }
  }
}
```

### Continue.dev

Add to `~/.continue/config.json`:

```json
{
  "mcpServers": [
    {
      "name": "blender",
      "command": "python",
      "args": ["-m", "mcp_anything.blender.server"]
    }
  ]
}
```

### SSE Transport (remote access)

For remote or multi-client scenarios, run the server over SSE:

```python
# server.py — add SSE option
import sys

if __name__ == "__main__":
    if "--sse" in sys.argv:
        mcp.run(transport="sse", host="0.0.0.0", port=8765)
    else:
        mcp.run()  # default: stdio
```

Then configure clients with the HTTP URL:

```json
{
  "mcpServers": {
    "blender": {
      "url": "http://localhost:8765/sse"
    }
  }
}
```

---

## Key Principles Reference

### The Golden Rules

1. **Every tool returns a dict.** Never return a string, number, or list as the top-level result. Wrap in `{"result": ...}` if needed.

2. **Tools mutate state; resources read state.** Never modify `_state` inside a `@mcp.resource()` function.

3. **Always call `state.snapshot()` before mutating.** Every tool that changes state must snapshot first. No exceptions.

4. **Never raise exceptions from tools.** Catch all expected errors and return `{"error": "..."}` dicts instead. Only let truly unexpected internal errors propagate.

5. **Tool names are `{domain}_{verb}`.** Use snake_case. Domain first, then verb. E.g., `scene_create`, not `create_scene`.

6. **All parameters have Pydantic Field descriptions.** Every parameter must be annotated with `Annotated[type, Field(description="...")]` so agents know what to pass.

7. **`history_undo`, `history_redo`, `history_list` are required.** Every server must include these three tools.

8. **Typed parameters only.** Use Python type annotations (`str`, `int`, `float`, `bool`, `list`, `Optional[X]`). Avoid `Any` in tool signatures.

9. **No implicit state assumptions.** Tools that require a scene to be open should check and return `{"error": "no scene open"}` rather than crashing.

10. **Package namespace is `mcp_anything.*`.** No `__init__.py` in `mcp_anything/` itself.

### Parameter Design

| Good | Bad | Reason |
|---|---|---|
| `name: Annotated[str, Field(description="Scene name")]` | `name: str` | No description for agent |
| `engine: str = "CYCLES"` | `engine: str` | Required params are harder to call |
| `Optional[str] = None` for nullable | `str = ""` for nullable | Clearer intent |
| Enum values in description: `"CYCLES\|EEVEE"` | Just `str` | Agent knows valid options |

### Return Value Design

| Situation | Return Pattern |
|---|---|
| Object created | `{"id": ..., "name": ..., <properties>}` |
| Object updated | `{"updated": true, <new_state>}` |
| Object deleted | `{"deleted": true, "name": ...}` |
| List returned | `{"items": [...], "count": N}` |
| Boolean toggle | `{"enabled": bool, "name": ...}` |
| Error | `{"error": "message", "hint": "..."}` |
| Async job started | `{"status": "pending", "job_id": "..."}` |
| Async job polled | `{"status": "complete"|"pending"|"failed", "result": ...}` |

---

## Tool Design Patterns

### Pattern: Long-Running Operations (Async Jobs)

For operations that take time (rendering, exporting, compiling), use a job pattern:

```python
import threading
import uuid

_jobs: dict[str, dict] = {}  # module-level job registry

@mcp.tool()
def render_start(
    output_path: Annotated[str, Field(description="Output file path")],
) -> dict:
    """Start rendering. Returns a job_id immediately. Poll with render_status."""
    job_id = str(uuid.uuid4())[:8]
    _jobs[job_id] = {"status": "pending", "progress": 0, "output": None}

    def _do_render():
        try:
            # ... actual render work ...
            _jobs[job_id]["status"] = "complete"
            _jobs[job_id]["output"] = output_path
        except Exception as e:
            _jobs[job_id]["status"] = "failed"
            _jobs[job_id]["error"] = str(e)

    thread = threading.Thread(target=_do_render, daemon=True)
    thread.start()
    return {"status": "pending", "job_id": job_id}

@mcp.tool()
def render_status(
    job_id: Annotated[str, Field(description="Job ID from render_start")],
) -> dict:
    """Check render job status. Returns current status and result when complete."""
    if job_id not in _jobs:
        return {"error": f"Job '{job_id}' not found"}
    return {"job_id": job_id, **_jobs[job_id]}

@mcp.tool()
def render_cancel(
    job_id: Annotated[str, Field(description="Job ID to cancel")],
) -> dict:
    """Cancel a pending render job."""
    if job_id not in _jobs:
        return {"error": f"Job '{job_id}' not found"}
    if _jobs[job_id]["status"] != "pending":
        return {"error": f"Job '{job_id}' is not pending (status: {_jobs[job_id]['status']})"}
    _jobs[job_id]["status"] = "cancelled"
    return {"cancelled": True, "job_id": job_id}
```

### Pattern: Paginated Lists

For large collections, support pagination:

```python
@mcp.tool()
def object_list(
    type: Annotated[Optional[str], Field(description="Filter by type: MESH|LIGHT|CAMERA")] = None,
    offset: Annotated[int, Field(description="Start index")] = 0,
    limit: Annotated[int, Field(description="Max results (1-100)")] = 50,
) -> dict:
    """List objects in the scene with optional type filter and pagination."""
    objects = _state.project.get("objects", [])
    if type:
        objects = [o for o in objects if o.get("type") == type]
    total = len(objects)
    page = objects[offset : offset + limit]
    return {
        "items": page,
        "total": total,
        "offset": offset,
        "limit": limit,
        "has_more": (offset + limit) < total,
    }
```

### Pattern: Bulk Operations

```python
@mcp.tool()
def object_delete_many(
    names: Annotated[list[str], Field(description="List of object names to delete")],
) -> dict:
    """Delete multiple objects at once. Returns counts of deleted and not-found."""
    state.snapshot("delete many objects")
    objects = state.project.get("objects", [])
    deleted, not_found = [], []
    name_set = set(names)
    state.project["objects"] = [
        o for o in objects
        if o["name"] not in name_set or not deleted.append(o["name"])
    ]
    not_found = [n for n in names if n not in {o["name"] for o in deleted}]
    return {
        "deleted": deleted,
        "not_found": not_found,
        "deleted_count": len(deleted),
    }
```

### Pattern: Computed/Derived Resources

```python
@mcp.resource("<software>://stats/summary")
def get_stats_summary() -> dict:
    """High-level stats: object count by type, material count, etc."""
    objects = _state.project.get("objects", [])
    by_type: dict[str, int] = {}
    for obj in objects:
        t = obj.get("type", "UNKNOWN")
        by_type[t] = by_type.get(t, 0) + 1
    return {
        "total_objects": len(objects),
        "by_type": by_type,
        "materials": len(_state.project.get("materials", [])),
        "modified": _state.modified,
    }
```

---

## Quick Reference Card

Copy this summary when starting a new MCP-Anything harness.

### 7-Phase Checklist

```
Phase 1: Analysis
  [ ] Study software architecture and API
  [ ] Build domain model table
  [ ] Write <SOFTWARE>.md SOP

Phase 2: Architecture
  [ ] Tool inventory table (all tools)
  [ ] Resource URI list
  [ ] Prompt list
  [ ] State model JSON schema
  [ ] Error conventions documented

Phase 3: Implementation
  [ ] server.py with FastMCP init
  [ ] state.py MCPState subclass
  [ ] core/<domain>.py for each domain
  [ ] core/history.py (always required)
  [ ] @mcp.resource() for state views
  [ ] @mcp.prompt() for guided workflows
  [ ] __main__.py entry point
  [ ] setup.py + pyproject.toml
  [ ] mcp-config.json

Phase 4: Test Planning
  [ ] Tool coverage table (happy + error per tool)
  [ ] Workflow test scenarios

Phase 5: Test Implementation
  [ ] conftest.py (fixtures, state reset)
  [ ] test_tools.py (unit per tool)
  [ ] test_e2e.py (workflow tests)
  [ ] test_resources.py (resource content)
  [ ] All tests passing

Phase 6: SKILL.md
  [ ] skills/mcp-anything-<software>/SKILL.md
  [ ] Tool table (auto-generated)
  [ ] Config snippets for all major clients
  [ ] Common patterns section

Phase 7: Publishing
  [ ] Build dist/
  [ ] Upload to PyPI
  [ ] Register in MCP-Hub
  [ ] README.md
```

### Key Commands

```bash
# Install dev
pip install -e ".[dev]"

# Run server
python -m mcp_anything.<software>.server

# Run tests
pytest mcp_anything/<software>/tests/ -v

# Build package
python -m build

# Publish to PyPI
twine upload dist/*

# Generate tool list (diagnostic)
python -c "
import asyncio
from fastmcp import Client
from mcp_anything.<software>.server import mcp
async def main():
    async with Client(mcp) as c:
        tools = await c.list_tools()
        for t in tools: print(f'{t.name}: {t.description.splitlines()[0]}')
asyncio.run(main())
"
```

### Required Tools (Every Server)

```
history_undo       — undo last operation
history_redo       — redo last undone
history_list       — show undo/redo stacks
scene_info         — current state summary (or equivalent)
```

### Tool Return Convention

```python
# Success
return {"<entity>": {...}, "created": True}  # or relevant keys

# Error
return {"error": "Human-readable message", "hint": "What to do instead"}

# Async job started
return {"status": "pending", "job_id": "abc123"}

# Async job polled
return {"status": "complete", "result": {...}}
```

---

*MCP-Anything — because every software deserves to be agent-native.*
