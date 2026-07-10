# Installing MCP-Anything on Every Platform

One-line install on any platform, then add to your IDE. All 9 servers work everywhere.

---

## Auto-Installer (Recommended)

**macOS / Linux:**
```bash
curl -fsSL https://raw.githubusercontent.com/Zaymadkid/mcp-anything/master/install/install.sh | bash
```

**Windows (PowerShell):**
```powershell
iex (iwr https://raw.githubusercontent.com/Zaymadkid/mcp-anything/master/install/install.ps1)
```

The installer detects your IDE and configures it automatically.

---

## Manual Install

```bash
# Install any combination of servers
pip install mcp-anything-blender mcp-anything-gimp mcp-anything-browser
pip install mcp-anything-libreoffice mcp-anything-obs mcp-anything-inkscape
pip install mcp-anything-godot mcp-anything-unity mcp-anything-clihub

# Or install the hub to manage them
pip install mcp-anything-hub
mcp-hub install blender
```

---

## Platform Setup

### Claude Desktop

`~/Library/Application Support/Claude/claude_desktop_config.json` (macOS)  
`%APPDATA%\Claude\claude_desktop_config.json` (Windows)

```json
{
  "mcpServers": {
    "mcp-anything-blender":     { "command": "python", "args": ["-m", "mcp_anything.blender"] },
    "mcp-anything-gimp":        { "command": "python", "args": ["-m", "mcp_anything.gimp"] },
    "mcp-anything-browser":     { "command": "python", "args": ["-m", "mcp_anything.browser"] },
    "mcp-anything-libreoffice": { "command": "python", "args": ["-m", "mcp_anything.libreoffice"] },
    "mcp-anything-obs":         { "command": "python", "args": ["-m", "mcp_anything.obs"] },
    "mcp-anything-inkscape":    { "command": "python", "args": ["-m", "mcp_anything.inkscape"] },
    "mcp-anything-godot":       { "command": "python", "args": ["-m", "mcp_anything.godot"] },
    "mcp-anything-unity":       { "command": "python", "args": ["-m", "mcp_anything.unity"] },
    "mcp-anything-clihub":      { "command": "python", "args": ["-m", "mcp_anything.clihub"] }
  }
}
```

---

### OpenCode

`~/.config/opencode/opencode.jsonc`

```jsonc
{
  "mcp": {
    "mcp-anything-blender":     { "type": "local", "command": ["python", "-m", "mcp_anything.blender"] },
    "mcp-anything-gimp":        { "type": "local", "command": ["python", "-m", "mcp_anything.gimp"] },
    "mcp-anything-browser":     { "type": "local", "command": ["python", "-m", "mcp_anything.browser"] },
    "mcp-anything-libreoffice": { "type": "local", "command": ["python", "-m", "mcp_anything.libreoffice"] },
    "mcp-anything-obs":         { "type": "local", "command": ["python", "-m", "mcp_anything.obs"] },
    "mcp-anything-inkscape":    { "type": "local", "command": ["python", "-m", "mcp_anything.inkscape"] },
    "mcp-anything-godot":       { "type": "local", "command": ["python", "-m", "mcp_anything.godot"] },
    "mcp-anything-unity":       { "type": "local", "command": ["python", "-m", "mcp_anything.unity"] },
    "mcp-anything-clihub":      { "type": "local", "command": ["python", "-m", "mcp_anything.clihub"] }
  }
}
```

---

### Cursor

`~/.cursor/mcp.json`

```json
{
  "mcpServers": {
    "mcp-anything-blender":  { "command": "python", "args": ["-m", "mcp_anything.blender"] },
    "mcp-anything-godot":    { "command": "python", "args": ["-m", "mcp_anything.godot"] },
    "mcp-anything-unity":    { "command": "python", "args": ["-m", "mcp_anything.unity"] },
    "mcp-anything-browser":  { "command": "python", "args": ["-m", "mcp_anything.browser"] },
    "mcp-anything-clihub":   { "command": "python", "args": ["-m", "mcp_anything.clihub"] }
  }
}
```

---

### Windsurf (Codeium)

`~/.codeium/windsurf/mcp_config.json`

Same format as Cursor above.

---

### VS Code + Continue.dev

1. Install [Continue.dev extension](https://marketplace.visualstudio.com/items?itemName=Continue.continue)
2. Or install the MCP-Anything VS Code extension (see `plugins/vscode/`)
3. Edit `~/.continue/config.json`:

```json
{
  "mcpServers": [
    { "name": "mcp-anything-blender",  "command": "python", "args": ["-m", "mcp_anything.blender"] },
    { "name": "mcp-anything-godot",    "command": "python", "args": ["-m", "mcp_anything.godot"] },
    { "name": "mcp-anything-unity",    "command": "python", "args": ["-m", "mcp_anything.unity"] },
    { "name": "mcp-anything-browser",  "command": "python", "args": ["-m", "mcp_anything.browser"] },
    { "name": "mcp-anything-clihub",   "command": "python", "args": ["-m", "mcp_anything.clihub"] }
  ]
}
```

---

### VS Code + Cline

1. Install [Cline extension](https://marketplace.visualstudio.com/items?itemName=saoudrizwan.claude-dev)
2. Open Cline settings → MCP Servers → Edit JSON:

```json
{
  "mcpServers": {
    "mcp-anything-blender":  { "command": "python", "args": ["-m", "mcp_anything.blender"], "disabled": false },
    "mcp-anything-godot":    { "command": "python", "args": ["-m", "mcp_anything.godot"],   "disabled": false },
    "mcp-anything-unity":    { "command": "python", "args": ["-m", "mcp_anything.unity"],   "disabled": false },
    "mcp-anything-browser":  { "command": "python", "args": ["-m", "mcp_anything.browser"], "disabled": false },
    "mcp-anything-clihub":   { "command": "python", "args": ["-m", "mcp_anything.clihub"],  "disabled": false }
  }
}
```

---

### VS Code + GitHub Copilot (MCP Preview)

In `.vscode/mcp.json` (workspace) or User Settings:

```json
{
  "servers": {
    "mcp-anything-blender":  { "type": "stdio", "command": "python", "args": ["-m", "mcp_anything.blender"] },
    "mcp-anything-godot":    { "type": "stdio", "command": "python", "args": ["-m", "mcp_anything.godot"] },
    "mcp-anything-unity":    { "type": "stdio", "command": "python", "args": ["-m", "mcp_anything.unity"] }
  }
}
```

---

### JetBrains IDEs (IntelliJ, PyCharm, WebStorm, etc.)

JetBrains AI Assistant supports MCP as of 2024.3+.

1. Go to **Settings → Tools → AI Assistant → Model Context Protocol**
2. Click **+** to add each server:
   - Name: `mcp-anything-godot`
   - Command: `python -m mcp_anything.godot`
3. Repeat for each server you want.

Or use the config file at `~/.config/JetBrains/mcp.json`:

```json
{
  "mcpServers": {
    "mcp-anything-godot":   { "command": "python", "args": ["-m", "mcp_anything.godot"] },
    "mcp-anything-unity":   { "command": "python", "args": ["-m", "mcp_anything.unity"] },
    "mcp-anything-blender": { "command": "python", "args": ["-m", "mcp_anything.blender"] }
  }
}
```

---

### Zed

`~/.config/zed/settings.json`:

```json
{
  "context_servers": {
    "mcp-anything-blender":  { "command": { "path": "python", "args": ["-m", "mcp_anything.blender"] } },
    "mcp-anything-godot":    { "command": { "path": "python", "args": ["-m", "mcp_anything.godot"] } },
    "mcp-anything-unity":    { "command": { "path": "python", "args": ["-m", "mcp_anything.unity"] } },
    "mcp-anything-browser":  { "command": { "path": "python", "args": ["-m", "mcp_anything.browser"] } }
  }
}
```

---

### Neovim + avante.nvim

In your `init.lua`:

```lua
require('avante').setup({
  mcp = {
    servers = {
      ["mcp-anything-blender"] = { command = "python", args = {"-m", "mcp_anything.blender"} },
      ["mcp-anything-godot"]   = { command = "python", args = {"-m", "mcp_anything.godot"} },
      ["mcp-anything-browser"] = { command = "python", args = {"-m", "mcp_anything.browser"} },
    }
  }
})
```

---

### Neovim + codecompanion.nvim

```lua
require('codecompanion').setup({
  strategies = {
    chat = {
      tools = {
        mcp = {
          servers = {
            { name = "blender",  cmd = {"python", "-m", "mcp_anything.blender"} },
            { name = "godot",    cmd = {"python", "-m", "mcp_anything.godot"} },
            { name = "unity",    cmd = {"python", "-m", "mcp_anything.unity"} },
          }
        }
      }
    }
  }
})
```

---

### Remote / SSE Transport

Run MCP-Anything as a remote server any agent connects to over HTTP:

```bash
# Start server on port 8080
python -m mcp_anything.blender --transport sse --host 0.0.0.0 --port 8080

# Connect from any MCP client via URL
```

Remote config for Claude Desktop / Cursor:
```json
{
  "mcpServers": {
    "blender-remote": {
      "url": "http://your-server:8080/sse"
    }
  }
}
```

---

## VS Code Extension

Install the MCP-Anything VS Code extension for one-click install and configuration:

```bash
cd plugins/vscode
npm install
npm run package   # generates mcp-anything.vsix
code --install-extension mcp-anything.vsix
```

Then use **Ctrl+Shift+P → MCP-Anything: Install Server** to install any server and auto-configure Continue.dev or Cline.

---

## Troubleshooting

**"Module not found: mcp_anything.xxx"**
```bash
pip install mcp-anything-xxx  # install the specific server
python -c "import mcp_anything.xxx"  # verify it works
```

**Server not appearing in IDE**
- Restart the IDE after adding to config
- Check the Python path in config matches your environment
- On Windows, use full path: `C:\Python311\python.exe`

**FastMCP version errors**
```bash
pip install "fastmcp>=2.0" --upgrade
```

**Check server health:**
```bash
python -m mcp_anything.blender --help
```
