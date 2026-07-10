## What does this PR do?

<!-- Describe your changes -->

## Type of change

- [ ] New harness (`<software>/agent-harness/`)
- [ ] Bug fix in existing harness
- [ ] Feature addition to existing harness
- [ ] Core framework improvement
- [ ] Documentation improvement
- [ ] CI/tooling change

## Harness checklist (for new harnesses)

- [ ] Follows `mcp_anything.<software>` namespace package structure
- [ ] Has `server.py` with FastMCP server and `@mcp.tool()` decorators
- [ ] Has `state.py` with MCPState (undo/redo)
- [ ] Has typed parameters (`Annotated[type, Field(description="...")]`)
- [ ] Has MCP Resources (`@mcp.resource()`) for reading state
- [ ] Has MCP Prompts (`@mcp.prompt()`) for guided workflows
- [ ] Has `tests/test_tools.py` with **100+ passing tests**
- [ ] Has `setup.py` with package name `mcp-anything-<software>`
- [ ] Has `mcp-config.json` with Claude Desktop and OpenCode configs
- [ ] Has `<SOFTWARE>.md` SOP document
- [ ] Has `skills/mcp-anything-<software>/SKILL.md`

## Test results

```
pytest <software>/agent-harness/ --tb=short -q

X passed, 0 failed
```

## Screenshots / demo

<!-- Add a code snippet showing the main tools in action -->
