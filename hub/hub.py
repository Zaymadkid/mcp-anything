"""MCP-Hub client for browsing and installing MCP-Anything harnesses."""
import json
import os
import subprocess
import sys
import urllib.request
from pathlib import Path
from typing import Optional

REGISTRY_URL = "https://raw.githubusercontent.com/your-org/mcp-anything/main/registry.json"
CACHE_DIR = Path.home() / ".cache" / "mcp-anything"
REGISTRY_CACHE = CACHE_DIR / "registry.json"
INSTALL_DIR = CACHE_DIR / "installed"

def _load_registry(refresh: bool = False) -> list[dict]:
    """Load the registry, using cache if available."""
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    
    if not refresh and REGISTRY_CACHE.exists():
        try:
            with open(REGISTRY_CACHE) as f:
                return json.load(f)
        except Exception:
            pass
    
    # Try to load from local registry.json first
    local = Path(__file__).parent.parent / "registry.json"
    if local.exists():
        with open(local) as f:
            data = json.load(f)
        with open(REGISTRY_CACHE, "w") as f:
            json.dump(data, f)
        return data
    
    # Fall back to remote
    try:
        with urllib.request.urlopen(REGISTRY_URL, timeout=10) as resp:
            data = json.loads(resp.read())
        with open(REGISTRY_CACHE, "w") as f:
            json.dump(data, f)
        return data
    except Exception as e:
        if REGISTRY_CACHE.exists():
            with open(REGISTRY_CACHE) as f:
                return json.load(f)
        return []

def list_servers(platform: Optional[str] = None) -> list[dict]:
    """List available MCP servers, optionally filtered by platform."""
    servers = _load_registry()
    if platform:
        servers = [s for s in servers if platform.lower() in s.get("name", "").lower()
                   or platform.lower() in s.get("description", "").lower()]
    return servers

def search_servers(query: str) -> list[dict]:
    """Search servers by keyword."""
    q = query.lower()
    return [
        s for s in _load_registry()
        if q in s.get("name", "").lower()
        or q in s.get("description", "").lower()
        or any(q in tag.lower() for tag in s.get("tags", []))
    ]

def get_server_info(name: str) -> Optional[dict]:
    """Get info about a specific server."""
    for s in _load_registry():
        if s["name"].lower() == name.lower():
            return s
    return None

def install_server(name: str) -> dict:
    """Install a server from PyPI."""
    info = get_server_info(name)
    if not info:
        raise ValueError(f"Server '{name}' not found in registry")
    
    package = info.get("package", f"mcp-anything-{name}")
    result = subprocess.run(
        [sys.executable, "-m", "pip", "install", package],
        capture_output=True, text=True
    )
    if result.returncode != 0:
        raise RuntimeError(f"Install failed: {result.stderr}")
    
    return {"installed": package, "name": name}

def get_mcp_config(name: str, client: str = "claude") -> dict:
    """Get MCP client config for a server."""
    info = get_server_info(name)
    if not info:
        raise ValueError(f"Server '{name}' not found in registry")
    
    module = info.get("module", f"mcp_anything.{name}.server")
    server_config = {
        "command": sys.executable,
        "args": ["-m", module],
    }
    if info.get("env"):
        server_config["env"] = info["env"]
    
    return {name: server_config}
