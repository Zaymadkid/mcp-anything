---
name: mcp-anything
description: >
  Use this skill whenever the user wants to generate an MCP server for any software,
  CLI tool, REST API, game engine, or application. Trigger on: "make me an MCP server
  for X", "generate MCP tools for X", "make X agent-native", "create MCP harness for X",
  "wrap X as MCP", "add MCP support for X".
---

# MCP-Anything Skill

Generate a complete, pip-installable MCP server for any software in 7 phases.
The output is a `mcp-anything-<software>` package with typed FastMCP tools, undo/redo state,
100+ passing tests, and ready-to-paste MCP client configs.

---

## Phase 0 — Discovery (ALWAYS do this first)

**Before writing a single line of code, ask the user these questions.**
Ask them all at once in one message so they can answer together.
Do NOT skip this phase — the answers shape everything that gets built.

```
Before I build your MCP server, I have a few quick questions:

1. **What software is this for?**
   (Name, version if relevant, GitHub URL if open source)

2. **What do you want agents to be able to DO with it?**
   (e.g. "create projects, add tracks, apply filters, export audio"
    or "search the database, insert records, run queries"
    or "open scenes, add objects, render images")
   Be as specific or as vague as you like — I'll fill in the gaps.

3. **Are there specific tool names you want?**
   (e.g. "I want a `project_create` and a `track_add` tool"
    or just "you decide based on the software")

4. **Any specific workflows an agent should be able to run?**
   (e.g. "a full podcast production from recording to export"
    or "a game level build from empty scene to playable level")

5. **How does the software run?**
   (CLI with flags? REST API? Python library? Desktop GUI only?)

6. **Anything you definitely DON'T want in the server?**
   (features to skip, operations that are too risky to expose, etc.)
```

Wait for the user's answers. Then use them to shape the architecture.

**If the user already gave enough detail** (e.g. "make an MCP server for Audacity with tools for managing tracks, applying effects, and exporting"), skip to Phase 1 — don't ask questions they already answered.

**If the user is vague** (e.g. "make an MCP server for Audacity"), ask all questions above.

---

## What You're Building

Every generated server has this structure:

```
<software>/agent-harness/
├── <SOFTWARE>.md              # Architecture analysis SOP
├── setup.py                   # pip install mcp-anything-<software>
├── mcp-config.json            # Claude Desktop / OpenCode / Cursor configs
└── mcp_anything/              # NO __init__.py here (PEP 420 namespace)
    └── <software>/
        ├── __init__.py
        ├── __main__.py        # python -m mcp_anything.<software>
        ├── server.py          # FastMCP: tools, resources, prompts
        ├── state.py           # MCPState: 50-level undo/redo
        └── core/              # Domain modules — pure dict operations
            ├── __init__.py
            └── *.py           # one file per domain (scene, layer, track, etc.)
        └── tests/
            ├── __init__.py
            └── test_tools.py  # 100+ tests, all must pass
```

---

## Phase 1 — Software Analysis

Using the user's answers from Phase 0, study the software. Write `<SOFTWARE>.md` covering:

- **What is the data model?** What does "a project" look like as a Python dict?
- **What are the key domains?** (e.g. scenes, objects, tracks, layers, nodes)
- **What are the main operations?** CRUD per domain + cross-domain operations
- **How does the real software run?** (CLI flags, headless mode, API, subprocess)

**Key rule:** all core operations work on plain Python dicts. No actual software install needed for tests.

---

## Phase 2 — Architecture Design

Using the user's answers, design the MCP surface. Before writing code, **show the user a short summary** of what you're planning to build and confirm:

```
Here's what I'm planning to build:

**Package:** mcp-anything-<software>
**Tools (~N):**
  - domain_create — [what it does]
  - domain_add — [what it does]
  - domain_remove — [what it does]
  - ... (list all planned tools)

**Workflows:** [list the prompt workflows]
**Resources:** [list read-only state endpoints]

Does this look right, or do you want to adjust anything before I start?
```

Wait for confirmation. If they say go ahead, build it. If they want changes, update the plan first.

**Tools** (one per operation):
- Naming: `{domain}_{verb}` — `scene_create`, `track_add`, `node_remove`
- Every tool returns a `dict` (JSON-serializable)
- Group by domain: scene tools, layer tools, filter tools, etc.
- **Include the specific tools the user asked for in Phase 0**

**Resources** (read-only state, no side effects):
- URIs: `<software>://{domain}/current` or `<software>://{domain}/list`
- At least 2 resources per server

**Prompts** (guided workflow templates):
- At least 1 prompt showing a complete workflow
- Returns a string with step-by-step tool call sequence

**State model:**
- One `MCPState` subclass per server
- Holds project dict + 50-level undo/redo stack

---

## Phase 3 — Implementation

### `state.py` — Copy this pattern exactly:

```python
import copy, json, os
from typing import Optional

class <Software>State:
    def __init__(self):
        self._project: dict = {}
        self._project_path: Optional[str] = None
        self._undo_stack: list = []
        self._redo_stack: list = []
        self._modified: bool = False

    def snapshot(self, description: str = "") -> None:
        self._undo_stack.append({"desc": description, "data": copy.deepcopy(self._project)})
        if len(self._undo_stack) > 50:
            self._undo_stack.pop(0)
        self._redo_stack.clear()
        self._modified = True

    def undo(self) -> str:
        if not self._undo_stack:
            raise RuntimeError("Nothing to undo")
        entry = self._undo_stack.pop()
        self._redo_stack.append({"desc": entry["desc"], "data": copy.deepcopy(self._project)})
        self._project = entry["data"]
        return entry["desc"]

    def redo(self) -> str:
        if not self._redo_stack:
            raise RuntimeError("Nothing to redo")
        entry = self._redo_stack.pop()
        self._undo_stack.append({"desc": entry["desc"], "data": copy.deepcopy(self._project)})
        self._project = entry["data"]
        return entry["desc"]

    @property
    def project(self) -> dict:
        return self._project

    def has_project(self) -> bool:
        return bool(self._project)

    def set_project(self, data: dict, path: Optional[str] = None):
        self._project = data
        self._project_path = path
        self._modified = False

    def save(self, path: Optional[str] = None) -> str:
        save_path = path or self._project_path
        if not save_path:
            raise RuntimeError("No save path")
        os.makedirs(os.path.dirname(os.path.abspath(save_path)), exist_ok=True)
        with open(save_path, "w") as f:
            json.dump(self._project, f, indent=2)
        self._project_path = save_path
        self._modified = False
        return save_path

    def status(self) -> dict:
        return {
            "has_project": self.has_project(),
            "modified": self._modified,
            "undo_levels": len(self._undo_stack),
            "redo_levels": len(self._redo_stack),
        }
```

### `server.py` — FastMCP server template:

```python
from fastmcp import FastMCP
from typing import Annotated, Optional
from pydantic import Field
import json

from mcp_anything.<software>.state import <Software>State
from mcp_anything.<software>.core import <domain> as domain_mod

mcp = FastMCP("<Software>", version="1.0.0",
              instructions="One-line description of what this server does.")
_state = <Software>State()

def _require_project() -> dict:
    if not _state.has_project():
        raise RuntimeError("No active project. Call project_create first.")
    return _state.project

# ── Tools ────────────────────────────────────────────────────────

@mcp.tool()
def project_create(
    name: Annotated[str, Field(description="Project name")] = "untitled",
) -> dict:
    """Create a new project. Returns project info."""
    project = domain_mod.create_project(name=name)
    _state.set_project(project)
    return domain_mod.get_info(project)

@mcp.tool()
def thing_add(
    thing_type: Annotated[str, Field(description="Type of thing to add")],
    name: Annotated[Optional[str], Field(description="Name (auto-generated if omitted)")] = None,
) -> dict:
    """Add a thing to the project."""
    project = _require_project()
    _state.snapshot(f"Add {thing_type}")
    return domain_mod.add_thing(project, thing_type=thing_type, name=name)

@mcp.tool()
def session_undo() -> dict:
    """Undo the last operation."""
    return {"undone": _state.undo(), **_state.status()}

@mcp.tool()
def session_redo() -> dict:
    """Redo the last undone operation."""
    return {"redone": _state.redo(), **_state.status()}

@mcp.tool()
def session_status() -> dict:
    """Get session status."""
    return _state.status()

# ── Resources ────────────────────────────────────────────────────

@mcp.resource("<software>://project/current")
def resource_project() -> str:
    if not _state.has_project():
        return json.dumps({"error": "No project"})
    return json.dumps(domain_mod.get_info(_state.project), indent=2)

# ── Prompts ──────────────────────────────────────────────────────

@mcp.prompt()
def main_workflow() -> str:
    """Guide the agent through a complete workflow."""
    return """Step-by-step workflow:
1. project_create(name="MyProject")
2. thing_add(thing_type="example")
3. session_status()  # check what you have
4. session_undo()    # undo any mistake
"""

if __name__ == "__main__":
    mcp.run()
```

### Core module pattern (`core/<domain>.py`):

```python
"""<Domain> operations — pure dict, no external deps."""
import time
from typing import Optional

VALID_TYPES = ["type_a", "type_b", "type_c"]

def create_project(name: str = "untitled") -> dict:
    if not name:
        raise ValueError("Name cannot be empty")
    return {
        "name": name,
        "created_at": time.time(),
        "things": [],
    }

def get_info(project: dict) -> dict:
    return {
        "name": project.get("name"),
        "thing_count": len(project.get("things", [])),
    }

def add_thing(project: dict, thing_type: str, name: Optional[str] = None) -> dict:
    if thing_type not in VALID_TYPES:
        raise ValueError(f"Unknown type: {thing_type}. Must be one of {VALID_TYPES}")
    things = project.setdefault("things", [])
    idx = len(things)
    thing = {
        "index": idx,
        "name": name or f"{thing_type}{idx}",
        "type": thing_type,
    }
    things.append(thing)
    return thing

def remove_thing(project: dict, index: int) -> dict:
    things = project.get("things", [])
    if index < 0 or index >= len(things):
        raise IndexError(f"Index {index} out of range")
    removed = things.pop(index)
    for i, t in enumerate(things):
        t["index"] = i
    return removed

def list_things(project: dict) -> list:
    return project.get("things", [])
```

---

## Phase 4 — Test Planning

Plan tests for every function. Aim for 100+ tests. Categories:

- **State tests**: snapshot/undo/redo/stack-limit/save-load
- **Create tests**: valid inputs, invalid inputs, edge cases
- **CRUD tests**: add/remove/get/list for every domain object
- **Validation tests**: every ValueError, IndexError, RuntimeError path
- **Integration tests**: multi-step workflows

---

## Phase 5 — Test Implementation

```python
"""Tests for <Software> MCP server."""
import pytest
from mcp_anything.<software>.state import <Software>State
from mcp_anything.<software>.core import <domain> as domain_mod

class TestState:
    def test_undo(self):
        s = <Software>State()
        s.set_project({"val": 1})
        s.snapshot("before")
        s.project["val"] = 2
        s.undo()
        assert s.project["val"] == 1

    def test_undo_empty_raises(self):
        s = <Software>State()
        with pytest.raises(RuntimeError):
            s.undo()

    def test_redo(self):
        s = <Software>State()
        s.set_project({"val": 1})
        s.snapshot("before")
        s.project["val"] = 2
        s.undo()
        s.redo()
        assert s.project["val"] == 2

class TestDomain:
    def test_create_valid(self):
        p = domain_mod.create_project("Test")
        assert p["name"] == "Test"

    def test_create_empty_name_raises(self):
        with pytest.raises(ValueError):
            domain_mod.create_project("")

    def test_add_valid_type(self):
        p = domain_mod.create_project("P")
        t = domain_mod.add_thing(p, "type_a")
        assert t["type"] == "type_a"
        assert len(domain_mod.list_things(p)) == 1

    def test_add_invalid_type_raises(self):
        p = domain_mod.create_project("P")
        with pytest.raises(ValueError):
            domain_mod.add_thing(p, "invalid_type")

    def test_remove(self):
        p = domain_mod.create_project("P")
        domain_mod.add_thing(p, "type_a")
        domain_mod.add_thing(p, "type_b")
        domain_mod.remove_thing(p, 0)
        things = domain_mod.list_things(p)
        assert len(things) == 1
        assert things[0]["index"] == 0  # re-indexed

    def test_remove_out_of_range(self):
        p = domain_mod.create_project("P")
        with pytest.raises(IndexError):
            domain_mod.remove_thing(p, 0)
```

### The Run → Fix → Loop (MANDATORY)

After writing the tests, do NOT just say "run this" and move on.
**You run the tests yourself, read the output, fix every failure, and loop until zero failures.**

```
Loop:
  1. Run:  pytest <software>/agent-harness/ -v --tb=short
  2. Read the output completely
  3. If any failures:
       - Read each failure message carefully
       - Identify whether the bug is in the TEST or the CORE MODULE
         (tests should match what the code actually does — fix the code, not the test,
          unless the test itself has a logic error)
       - Fix the file that's wrong
       - Go back to step 1
  4. If 0 failures → move to Phase 6
```

**Fix rules:**
- `AssertionError` → usually the core module logic is wrong, fix the module
- `ImportError` → missing import or wrong module path, fix the import
- `TypeError` → wrong number of args or wrong types, fix the function signature
- `KeyError` / `IndexError` → off-by-one or missing key in a dict, fix the data structure
- A test that was written wrong → fix the test so it correctly tests the real behavior
- **Never delete a test to make it pass** — fix the underlying issue

**Never leave this phase with failures.** If you're stuck on one failure after 3 attempts, explain what's happening and ask the user for guidance instead of skipping it.

**Target: 100+ tests, 0 failures.**

---

## Phase 6 — SKILL.md

Create `skills/mcp-anything-<software>/SKILL.md`:

```markdown
---
name: mcp-anything-<software>
description: Use when controlling <software> via MCP tools
---

# <Software> MCP Server

Install: `pip install mcp-anything-<software>`

## Tools
- `project_create` — create a new project
- `thing_add` — add a thing
- [list all tools]

## Quick workflow
1. project_create(name="MyProject")
2. thing_add(thing_type="type_a")
3. session_status()
```

---

## Phase 7 — Package

### `setup.py`:
```python
from setuptools import setup, find_namespace_packages
setup(
    name="mcp-anything-<software>",
    version="1.0.0",
    description="MCP server for <software>",
    packages=find_namespace_packages(include=["mcp_anything.*"]),
    python_requires=">=3.10",
    install_requires=["fastmcp>=2.0"],
)
```

### `mcp-config.json`:
```json
{
  "claude_desktop": {
    "add_to_mcpServers": {
      "mcp-anything-<software>": {
        "command": "python",
        "args": ["-m", "mcp_anything.<software>"]
      }
    }
  },
  "opencode": {
    "add_to_mcp": {
      "mcp-anything-<software>": {
        "type": "local",
        "command": ["python", "-m", "mcp_anything.<software>"]
      }
    }
  }
}
```

Install locally:
```bash
cd <software>/agent-harness
pip install -e .
python -m mcp_anything.<software> --help
```

---

## Critical Rules

1. **No external deps in core modules** — pure Python dicts, no imports of the actual software
2. **All tools return dict or list** — always JSON-serializable
3. **All parameters typed** — `Annotated[type, Field(description="...")]`
4. **snapshot() before every mutation** — enables undo
5. **Re-index after remove** — always update `index` field after popping from lists
6. **100+ tests, all passing** — run `pytest` before declaring done
7. **`instructions=` not `description=`** in `FastMCP()` constructor (FastMCP 3.x)
8. **PEP 420 namespace** — NO `__init__.py` in the `mcp_anything/` parent directory

## FastMCP Version Notes

FastMCP 3.x uses `instructions=` instead of `description=`:
```python
mcp = FastMCP("Name", version="1.0.0", instructions="description here")
```

## Reference Implementations

Look at these complete working examples in the mcp-anything repo:
- `blender/agent-harness/` — 3D, multiple domains, bpy script generation
- `godot/agent-harness/` — game engine, GDScript templates
- `gimp/agent-harness/` — image editing, filters, layers

## Example: Complete 5-minute build for a simple CLI tool

```
User: Make me an MCP server for the 'jq' JSON processor

AI follows HARNESS.md:
Phase 1: jq parses/transforms JSON. Project = {"input_json": str, "queries": [], "output": None}
Phase 2: Tools: project_create, query_add, query_run, query_list, output_get
Phase 3: Implement using subprocess to call jq, state holds input + query history
Phase 5: 80+ tests using mock subprocess
Phase 7: pip install mcp-anything-jq
```
