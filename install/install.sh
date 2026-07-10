#!/usr/bin/env bash
# MCP-Anything Installer for macOS/Linux
# Usage: curl -fsSL https://raw.githubusercontent.com/Zaymadkid/mcp-anything/master/install/install.sh | bash

set -e

SERVERS="${1:-all}"
PYTHON="${PYTHON:-python3}"
ALL_SERVERS="blender gimp browser libreoffice obs inkscape clihub godot unity"

echo ""
echo "  MCP-Anything Installer"
echo "  Making ALL Software MCP-Native"
echo ""

# Check Python
if ! command -v "$PYTHON" &>/dev/null; then
    echo "ERROR: Python not found. Install Python 3.10+ first."
    exit 1
fi
PY_VERSION=$("$PYTHON" --version 2>&1)
echo "Using: $PY_VERSION ($PYTHON)"

# Determine what to install
if [ "$SERVERS" = "all" ]; then
    TO_INSTALL=$ALL_SERVERS
else
    TO_INSTALL=$(echo "$SERVERS" | tr ',' ' ')
fi

echo ""
echo "Installing servers: $TO_INSTALL"
for server in $TO_INSTALL; do
    echo -n "  mcp-anything-$server... "
    "$PYTHON" -m pip install "mcp-anything-$server" -q && echo "OK" || echo "FAILED"
done

echo ""
echo "Detecting your IDE/agent..."

# Claude Desktop (macOS)
CLAUDE_MAC="$HOME/Library/Application Support/Claude/claude_desktop_config.json"
CLAUDE_WIN="$APPDATA/Claude/claude_desktop_config.json"
if [ -d "$HOME/Library/Application Support/Claude" ]; then
    echo "  Detected: Claude Desktop (macOS)"
    CLAUDE_DIR="$HOME/Library/Application Support/Claude"
    CONFIG="{\"mcpServers\":{"
    FIRST=true
    for server in $TO_INSTALL; do
        [ "$FIRST" = true ] || CONFIG="${CONFIG},"
        CONFIG="${CONFIG}\"mcp-anything-${server}\":{\"command\":\"$PYTHON\",\"args\":[\"-m\",\"mcp_anything.${server}\"]}"
        FIRST=false
    done
    CONFIG="${CONFIG}}}"
    echo "$CONFIG" | python3 -m json.tool > "$CLAUDE_MAC"
    echo "  Claude Desktop configured: $CLAUDE_MAC"
fi

# OpenCode
OPENCODE="$HOME/.config/opencode/opencode.jsonc"
if [ -f "$OPENCODE" ]; then
    echo "  Detected: OpenCode"
    echo "  See docs/INSTALL.md to add MCP servers to $OPENCODE"
fi

# Cursor
CURSOR="$HOME/.cursor/mcp.json"
if [ -d "$HOME/.cursor" ]; then
    echo "  Detected: Cursor"
    CONFIG="{\"mcpServers\":{"
    FIRST=true
    for server in $TO_INSTALL; do
        [ "$FIRST" = true ] || CONFIG="${CONFIG},"
        CONFIG="${CONFIG}\"mcp-anything-${server}\":{\"command\":\"$PYTHON\",\"args\":[\"-m\",\"mcp_anything.${server}\"]}"
        FIRST=false
    done
    CONFIG="${CONFIG}}}"
    echo "$CONFIG" | python3 -m json.tool > "$CURSOR"
    echo "  Cursor configured: $CURSOR"
fi

# Windsurf
WINDSURF="$HOME/.codeium/windsurf/mcp_config.json"
if [ -d "$HOME/.codeium/windsurf" ]; then
    echo "  Detected: Windsurf"
    CONFIG="{\"mcpServers\":{"
    FIRST=true
    for server in $TO_INSTALL; do
        [ "$FIRST" = true ] || CONFIG="${CONFIG},"
        CONFIG="${CONFIG}\"mcp-anything-${server}\":{\"command\":\"$PYTHON\",\"args\":[\"-m\",\"mcp_anything.${server}\"]}"
        FIRST=false
    done
    CONFIG="${CONFIG}}}"
    echo "$CONFIG" | python3 -m json.tool > "$WINDSURF"
    echo "  Windsurf configured: $WINDSURF"
fi

echo ""
echo "Done! Restart your IDE/agent to load the new MCP servers."
echo ""
echo "Quick test:"
echo "  $PYTHON -m mcp_anything.blender --help"
