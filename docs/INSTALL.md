# Installing MCP-Anything

Generated servers work in every IDE and agent that supports MCP.
Pick your platform below for copy-paste config.

---

## Auto-Installer

Detects your IDE and configures it automatically.

**macOS / Linux:**
```bash
curl -fsSL https://raw.githubusercontent.com/Zaymadkid/mcp-anything/master/install/install.sh | bash
```

**Windows (PowerShell):**
```powershell
iex (iwr https://raw.githubusercontent.com/Zaymadkid/mcp-anything/master/install/install.ps1)
```

---

## Install a Server

```bash
pip install mcp-anything-blender      # or any other server name
pip install mcp-anything-hub          # browse & manage all servers
mcp-hub list
mcp-hub install godot
```

---

## Claude Desktop

**Config path:**
- macOS: `~/Library/Application Support/Claude/claude_desktop_config.json`
- Windows: `%APPDATA%\Claude\claude_desktop_config.json`

```json
{
  "mcpServers": {
    "blender":     { "command": "python", "args": ["-m", "mcp_anything.blender"] },
    "gimp":        { "command": "python", "args": ["-m", "mcp_anything.gimp"] },
    "godot":       { "command": "python", "args": ["-m", "mcp_anything.godot"] },
    "unity":       { "command": "python", "args": ["-m", "mcp_anything.unity"] },
    "browser":     { "command": "python", "args": ["-m", "mcp_anything.browser"] },
    "libreoffice": { "command": "python", "args": ["-m", "mcp_anything.libreoffice"] },
    "obs":         { "command": "python", "args": ["-m", "mcp_anything.obs"] },
    "inkscape":    { "command": "python", "args": ["-m", "mcp_anything.inkscape"] },
    "clihub":      { "command": "python", "args": ["-m", "mcp_anything.clihub"] }
  }
}
```

Restart Claude Desktop after editing.

---

## OpenCode

**Add the skill (generator) and any servers you want:**

`~/.config/opencode/opencode.jsonc`:
```jsonc
{
  "plugin": [
    "superpowers@git+https://github.com/obra/superpowers.git",
    "mcp-anything@git+https://github.com/Zaymadkid/mcp-anything.git"
  ],
  "mcp": {
    "blender": { "type": "local", "command": ["python", "-m", "mcp_anything.blender"] },
    "godot":   { "type": "local", "command": ["python", "-m", "mcp_anything.godot"] }
  }
}
```

The plugin gives you the `mcp-anything` skill — just say *"make me an MCP server for X"*.

---

## Cursor

`~/.cursor/mcp.json`:
```json
{
  "mcpServers": {
    "blender":  { "command": "python", "args": ["-m", "mcp_anything.blender"] },
    "godot":    { "command": "python", "args": ["-m", "mcp_anything.godot"] },
    "unity":    { "command": "python", "args": ["-m", "mcp_anything.unity"] },
    "browser":  { "command": "python", "args": ["-m", "mcp_anything.browser"] },
    "clihub":   { "command": "python", "args": ["-m", "mcp_anything.clihub"] }
  }
}
```

---

## Windsurf (Codeium)

`~/.codeium/windsurf/mcp_config.json` — same format as Cursor above.

---

## VS Code + GitHub Copilot

Native MCP support added in VS Code 1.99+.

**Workspace** (`.vscode/mcp.json`):
```json
{
  "servers": {
    "blender":  { "type": "stdio", "command": "python", "args": ["-m", "mcp_anything.blender"] },
    "godot":    { "type": "stdio", "command": "python", "args": ["-m", "mcp_anything.godot"] },
    "browser":  { "type": "stdio", "command": "python", "args": ["-m", "mcp_anything.browser"] }
  }
}
```

**Global** (User Settings JSON):
```json
{
  "mcp.servers": {
    "blender": { "type": "stdio", "command": "python", "args": ["-m", "mcp_anything.blender"] }
  }
}
```

---

## VS Code + Cline

1. Install [Cline](https://marketplace.visualstudio.com/items?itemName=saoudrizwan.claude-dev)
2. Open Cline → Settings icon → MCP Servers → Edit JSON:

```json
{
  "mcpServers": {
    "blender":  { "command": "python", "args": ["-m", "mcp_anything.blender"], "disabled": false },
    "godot":    { "command": "python", "args": ["-m", "mcp_anything.godot"],   "disabled": false },
    "unity":    { "command": "python", "args": ["-m", "mcp_anything.unity"],   "disabled": false },
    "browser":  { "command": "python", "args": ["-m", "mcp_anything.browser"], "disabled": false },
    "clihub":   { "command": "python", "args": ["-m", "mcp_anything.clihub"],  "disabled": false }
  }
}
```

---

## VS Code + Continue.dev

1. Install [Continue](https://marketplace.visualstudio.com/items?itemName=Continue.continue)
2. Edit `~/.continue/config.json`:

```json
{
  "mcpServers": [
    { "name": "blender",  "command": "python", "args": ["-m", "mcp_anything.blender"] },
    { "name": "godot",    "command": "python", "args": ["-m", "mcp_anything.godot"] },
    { "name": "unity",    "command": "python", "args": ["-m", "mcp_anything.unity"] },
    { "name": "browser",  "command": "python", "args": ["-m", "mcp_anything.browser"] },
    { "name": "clihub",   "command": "python", "args": ["-m", "mcp_anything.clihub"] }
  ]
}
```

---

## VS Code + Roo Code

Same format as Cline. Settings → Roo Code → MCP Servers.

---

## VS Code + Augment Code

1. Install [Augment Code](https://marketplace.visualstudio.com/items?itemName=augment.vscode-augment)
2. Settings → Augment → MCP → Add server:
   - Name: `mcp-anything-blender`
   - Command: `python`
   - Args: `-m mcp_anything.blender`

---

## JetBrains AI Assistant

AI Assistant MCP support available in 2024.3+.

**Settings → Tools → AI Assistant → Model Context Protocol → +**

Or via config file `~/.config/JetBrains/mcp.json`:
```json
{
  "mcpServers": {
    "blender":  { "command": "python", "args": ["-m", "mcp_anything.blender"] },
    "godot":    { "command": "python", "args": ["-m", "mcp_anything.godot"] },
    "unity":    { "command": "python", "args": ["-m", "mcp_anything.unity"] },
    "browser":  { "command": "python", "args": ["-m", "mcp_anything.browser"] }
  }
}
```

Works in: IntelliJ IDEA, PyCharm, WebStorm, GoLand, Rider, CLion, DataGrip, Android Studio.

---

## Zed

`~/.config/zed/settings.json`:
```json
{
  "context_servers": {
    "blender": {
      "command": { "path": "python", "args": ["-m", "mcp_anything.blender"] }
    },
    "godot": {
      "command": { "path": "python", "args": ["-m", "mcp_anything.godot"] }
    },
    "unity": {
      "command": { "path": "python", "args": ["-m", "mcp_anything.unity"] }
    },
    "browser": {
      "command": { "path": "python", "args": ["-m", "mcp_anything.browser"] }
    }
  }
}
```

---

## Neovim — avante.nvim

```lua
-- init.lua
require('avante').setup({
  mcp = {
    servers = {
      ["blender"] = { command = "python", args = {"-m", "mcp_anything.blender"} },
      ["godot"]   = { command = "python", args = {"-m", "mcp_anything.godot"} },
      ["unity"]   = { command = "python", args = {"-m", "mcp_anything.unity"} },
      ["browser"] = { command = "python", args = {"-m", "mcp_anything.browser"} },
    }
  }
})
```

---

## Neovim — codecompanion.nvim

```lua
require('codecompanion').setup({
  strategies = {
    chat = {
      tools = {
        mcp = {
          servers = {
            { name = "blender", cmd = {"python", "-m", "mcp_anything.blender"} },
            { name = "godot",   cmd = {"python", "-m", "mcp_anything.godot"} },
            { name = "unity",   cmd = {"python", "-m", "mcp_anything.unity"} },
          }
        }
      }
    }
  }
})
```

---

## Emacs — gptel

```elisp
(setq gptel-mcp-servers
  '(("blender"  :command "python" :args ("-m" "mcp_anything.blender"))
    ("godot"    :command "python" :args ("-m" "mcp_anything.godot"))
    ("browser"  :command "python" :args ("-m" "mcp_anything.browser"))))
```

---

## Amazon Q Developer

Settings → MCP → Add server:
- Transport: stdio
- Command: `python -m mcp_anything.blender`

---

## Sourcegraph Cody

`~/.config/cody/mcp.json`:
```json
{
  "mcpServers": {
    "blender": { "command": "python", "args": ["-m", "mcp_anything.blender"] }
  }
}
```

---

## Raycast AI

1. Install Raycast + AI subscription
2. Extensions → MCP → Add server
3. Command: `python`, Args: `-m mcp_anything.blender`

---

## ChatGPT (OpenAI)

OpenAI supports MCP via the Responses API.

```python
from openai import OpenAI
client = OpenAI()

# Connect to MCP server
response = client.responses.create(
    model="gpt-4o",
    tools=[{"type": "mcp", "server": {"command": "python", "args": ["-m", "mcp_anything.blender"]}}],
    messages=[{"role": "user", "content": "Create a sphere in Blender"}]
)
```

---

## Remote / SSE Transport

Run on a server, connect from anywhere:

```bash
python -m mcp_anything.blender --transport sse --host 0.0.0.0 --port 8080
```

Connect any MCP client:
```json
{
  "mcpServers": {
    "blender-remote": { "url": "http://your-server:8080/sse" }
  }
}
```

---

## VS Code Extension (Optional)

Install the MCP-Anything extension for one-click install + auto-config:

```bash
cd plugins/vscode && npm install && npm run package
code --install-extension mcp-anything.vsix
```

**Ctrl+Shift+P → MCP-Anything: Install Server** — picks from list, installs via pip, configures Cline or Continue.dev automatically.

---

## Troubleshooting

**Server not found:**
```bash
pip install mcp-anything-<name>
python -c "import mcp_anything.<name>"   # verify import works
```

**Wrong Python path:** Use absolute path in config, e.g. `C:\Python311\python.exe`

**FastMCP errors:**
```bash
pip install "fastmcp>=2.0" --upgrade
```

**Test that a server starts:**
```bash
python -m mcp_anything.blender --help
```
