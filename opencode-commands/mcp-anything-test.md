---
name: mcp-anything:test
description: Run tests for an MCP-Anything harness
---

Run tests for the MCP server harness at `$ARGUMENTS`:

```bash
cd <harness-dir>
pip install -e .
pytest tests/ -v --tb=short
```

Report results and fix any failures.
