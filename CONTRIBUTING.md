# Contributing to MCP-Anything

We welcome contributions! The best way to contribute is to add a new MCP server harness for any software that agents should be able to control.

## Adding a New Harness

### Prerequisites

- Python 3.10+
- `pip install fastmcp pytest`
- The target software (optional — tests use dict-based state that doesn't require the actual software)

### Quick Start

1. **Read HARNESS.md** — The complete 7-phase spec for generating MCP servers
2. **Use the OpenCode command** — `/mcp-anything /path/to/software`
3. **Or follow the phases manually** — see below

### Manual Process (7 Phases)

#### Phase 1: Software Analysis
Study the target software's architecture. Write `<SOFTWARE>.md` covering:
- Core data model (what does "a project" look like as JSON?)
- Key domains and operations
- How agents will use it

#### Phase 2: Architecture Design
Design your MCP surface:
- Tool groups (one per domain: scene, object, material, etc.)
- Tool naming: `{domain}_{verb}` — `scene_create`, `object_add`
- Resources: `<software>://{domain}/current` for read-only state
- Prompts: guided workflow templates

#### Phase 3: Implementation

**File structure:**
```
<software>/agent-harness/
├── <SOFTWARE>.md
├── setup.py                      # package: mcp-anything-<software>
├── mcp-config.json
└── mcp_anything/                 # NO __init__.py here (PEP 420)
    └── <software>/
        ├── __init__.py
        ├── __main__.py
        ├── server.py             # FastMCP server
        ├── state.py              # MCPState subclass
        └── core/
            ├── __init__.py
            └── *.py              # Domain modules
        └── tests/
            ├── __init__.py
            └── test_tools.py     # 100+ tests
```

**FastMCP server pattern:**
```python
from fastmcp import FastMCP
from typing import Annotated, Optional
from pydantic import Field

mcp = FastMCP("SoftwareName", version="1.0.0",
              description="One-line description")

@mcp.tool()
def scene_create(
    name: Annotated[str, Field(description="Scene name")] = "untitled",
) -> dict:
    """Create a new scene. Returns scene info."""
    ...

@mcp.resource("software://scene/current")  
def current_scene() -> str:
    """Current scene state (read-only)."""
    return json.dumps(...)

@mcp.prompt()
def workflow() -> str:
    """Guide the agent through a workflow."""
    return "Step 1: ... Step 2: ..."
```

#### Phase 4-5: Tests
Write 100+ tests. Tests must:
- NOT require the actual software to be installed
- Use dict-based state (same as the core modules)
- Cover all tools, edge cases, and error conditions
- All pass: `pytest <software>/agent-harness/ -v`

#### Phase 6: SKILL.md
Create `skills/mcp-anything-<software>/SKILL.md` for AI agent discovery.

#### Phase 7: Package
```python
# setup.py
setup(
    name="mcp-anything-<software>",
    packages=find_namespace_packages(include=["mcp_anything.*"]),
    install_requires=["fastmcp>=2.0"],
    entry_points={
        "console_scripts": ["mcp-anything-<software>=mcp_anything.<software>.server:mcp.run"],
    },
)
```

### Submitting a PR

1. Fork the repo
2. Create your harness following the structure above
3. Ensure all tests pass: `pytest <software>/agent-harness/ -v`
4. Submit a PR using the PR template

### Standards

- **100+ tests minimum** per harness (more = better)
- **All tests must pass** — we don't merge broken tests
- **Typed parameters** — every tool parameter must have `Annotated[type, Field(description="...")]`
- **MCP Resources** — at least 2 resources for reading state
- **MCP Prompts** — at least 1 guided workflow prompt
- **No hard external deps** in tests — mock everything

## Reporting Bugs

Use the GitHub issue tracker with the Bug Report template.

## Questions?

Open a Discussion on GitHub.
