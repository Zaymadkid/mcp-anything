"""Run: python -m mcp_anything.blender [--transport stdio|sse|streamable-http] [--port 8765]

Transport options
-----------------
stdio            Default. Speak MCP over stdin/stdout (for Claude Desktop etc.)
sse              Server-Sent Events — run an HTTP server that streams via SSE.
streamable-http  Streamable HTTP — bidirectional streaming over HTTP.

Examples
--------
  # stdio (default — used by Claude Desktop / OpenCode MCP config):
  python -m mcp_anything.blender

  # SSE transport on port 8765 — use with a browser or SSE-aware MCP client:
  python -m mcp_anything.blender --transport sse --port 8765

  # Streamable HTTP transport:
  python -m mcp_anything.blender --transport streamable-http --port 8766
"""
import argparse


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Blender MCP Server",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        "--transport",
        default="stdio",
        choices=["stdio", "sse", "streamable-http"],
        help="MCP transport protocol (default: stdio)",
    )
    parser.add_argument(
        "--host",
        default="127.0.0.1",
        help="Bind address for SSE/HTTP transports (default: 127.0.0.1)",
    )
    parser.add_argument(
        "--port",
        type=int,
        default=8765,
        help="Bind port for SSE/HTTP transports (default: 8765)",
    )
    # parse_known_args so unknown pytest / MCP runner flags don't cause errors
    args, _unknown = parser.parse_known_args()

    from mcp_anything.blender.server import mcp  # import here to avoid circular at module level

    if args.transport in ("sse", "streamable-http"):
        mcp.run(transport=args.transport, host=args.host, port=args.port)
    else:
        mcp.run()  # stdio — default


if __name__ == "__main__":
    main()
