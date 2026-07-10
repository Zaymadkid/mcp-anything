# Security Policy

## Reporting a Vulnerability

If you discover a security vulnerability, please open a private GitHub Security Advisory rather than a public issue.

**Do not** run MCP-Anything servers with untrusted input without proper sandboxing. The `cli_run()` tool in the clihub harness executes subprocess commands — ensure the MCP server is not exposed to untrusted clients.
