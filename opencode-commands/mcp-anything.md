---
name: mcp-anything
description: Generate an MCP server harness for any software using the MCP-Anything methodology
---

Generate a complete MCP server harness for the software at `$ARGUMENTS` using the MCP-Anything HARNESS.md methodology.

## Instructions

Read the HARNESS.md file in this repository, then execute all 7 phases:

1. **Phase 1: Software Analysis** — Study the target software's APIs, data model, key operations
2. **Phase 2: Architecture Design** — Design tool groups, resources, prompts
3. **Phase 3: Implementation** — Build the FastMCP server with typed tools
4. **Phase 4: Test Planning** — Plan unit and integration tests
5. **Phase 5: Test Implementation** — Write and run tests
6. **Phase 6: SKILL.md Generation** — Generate AI-discoverable skill definition
7. **Phase 7: Publishing** — Create setup.py, install locally

## Output Structure

```
<software>/
└── agent-harness/
    ├── <SOFTWARE>.md          # SOP document
    ├── setup.py               # PyPI config
    ├── mcp-config.json        # MCP client config
    └── mcp_anything/          # NO __init__.py (namespace package)
        └── <software>/
            ├── __init__.py
            ├── __main__.py
            ├── server.py      # FastMCP server
            ├── state.py       # State management
            ├── core/          # Domain modules
            └── tests/
                └── test_tools.py
```

## Key Requirements

- Use `fastmcp` library
- Tool names: `{domain}_{verb}` (e.g., `scene_create`, `object_add`)
- All tools return dicts (JSON-serializable)
- Typed parameters with Pydantic Field descriptions
- Include `@mcp.resource()` for read-only state
- Include `@mcp.prompt()` for guided workflows
- 50-level undo/redo via MCPState
- Tests for all tools

Refer to the `blender/agent-harness/` directory as a complete reference implementation.
