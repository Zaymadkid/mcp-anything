#!/usr/bin/env python3
"""MCP-Hub CLI — Browse and install MCP-Anything harnesses."""
import json
import sys

def main():
    args = sys.argv[1:]
    if not args or args[0] in ("help", "--help", "-h"):
        print(_HELP)
        return
    
    cmd = args[0]
    rest = args[1:]
    
    from hub.hub import list_servers, search_servers, get_server_info, install_server, get_mcp_config
    
    if cmd == "list":
        servers = list_servers()
        if not servers:
            print("No servers in registry.")
            return
        for s in servers:
            print(f"  {s['name']:<20} {s.get('description', '')[:60]}")
    
    elif cmd == "search":
        if not rest:
            print("Usage: mcp-hub search <query>")
            return
        results = search_servers(" ".join(rest))
        if not results:
            print(f"No results for '{' '.join(rest)}'")
            return
        for s in results:
            print(f"  {s['name']:<20} {s.get('description', '')[:60]}")
    
    elif cmd == "info":
        if not rest:
            print("Usage: mcp-hub info <name>")
            return
        info = get_server_info(rest[0])
        if not info:
            print(f"Server '{rest[0]}' not found.")
            return
        print(json.dumps(info, indent=2))
    
    elif cmd == "install":
        if not rest:
            print("Usage: mcp-hub install <name>")
            return
        result = install_server(rest[0])
        print(f"Installed: {result['installed']}")
    
    elif cmd == "config":
        if not rest:
            print("Usage: mcp-hub config <name> [claude|opencode]")
            return
        client = rest[1] if len(rest) > 1 else "claude"
        config = get_mcp_config(rest[0], client)
        print(json.dumps({"mcpServers": config}, indent=2))
    
    else:
        print(f"Unknown command: {cmd}")
        print(_HELP)

_HELP = """
mcp-hub — Browse and install MCP-Anything harnesses

Commands:
  list                    List all available MCP servers
  search <query>          Search by keyword
  info <name>             Show server details
  install <name>          Install a server from PyPI
  config <name> [client]  Get MCP client config (claude|opencode)

Examples:
  mcp-hub list
  mcp-hub search blender
  mcp-hub install blender
  mcp-hub config blender claude
"""

if __name__ == "__main__":
    main()
