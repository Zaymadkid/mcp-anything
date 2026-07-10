"""
CLI-Hub MCP Server — Bridge ALL CLI-Anything tools into MCP protocol.

Access 50+ CLI-Anything harnesses from clianything.cc directly through MCP tools.
Browse the registry, install any harness, and run CLI-Anything commands natively.

Run:
    python -m mcp_anything.clihub
"""

import json
import shutil
from typing import Annotated, Optional

from fastmcp import FastMCP
from pydantic import Field

from mcp_anything.clihub.core import installer as inst
from mcp_anything.clihub.core import registry as reg
from mcp_anything.clihub.core import runner
from mcp_anything.clihub.core import session as sess_mod

mcp = FastMCP(
    "CLI-Hub Bridge",
    version="1.0.0",
    instructions=(
        "Bridge to CLI-Anything (clianything.cc) — browse, install, and run "
        "any of 50+ CLI harnesses (Blender, GIMP, LibreOffice, OBS, Audacity, "
        "Zotero, Ollama, n8n, ComfyUI, and more) directly through MCP tools."
    ),
)


# ── Registry Tools ──────────────────────────────────────────────


@mcp.tool()
def cli_list(
    refresh: Annotated[
        bool, Field(description="Force refresh the registry cache")
    ] = False,
) -> list:
    """List all available CLI-Anything harnesses from clianything.cc. Returns 50+ tools."""
    return reg.list_clis(refresh)


@mcp.tool()
def cli_search(
    query: Annotated[
        str,
        Field(description="Search term — matches name, description, or category"),
    ],
    refresh: Annotated[bool, Field(description="Force refresh cache")] = False,
) -> list:
    """Search CLI-Anything harnesses by keyword. Searches name, description, and category."""
    return reg.search_clis(query, refresh)


@mcp.tool()
def cli_info(
    name: Annotated[
        str,
        Field(
            instructions="CLI harness name (e.g. 'blender', 'gimp', 'ollama')"
        ),
    ],
) -> dict:
    """Get detailed info about a specific CLI-Anything harness."""
    info = reg.get_cli_info(name)
    if not info:
        return {
            "error": f"CLI '{name}' not found. Use cli_list() to browse available CLIs."
        }
    return info


@mcp.tool()
def cli_categories(
    refresh: Annotated[bool, Field(description="Force refresh cache")] = False,
) -> list:
    """List all available categories in the CLI-Anything registry."""
    return reg.list_categories(refresh)


@mcp.tool()
def cli_by_category(
    category: Annotated[
        str,
        Field(
            instructions="Category name (e.g. 'image', '3d', 'audio', 'ai', 'video')"
        ),
    ],
    refresh: Annotated[bool, Field(description="Force refresh cache")] = False,
) -> list:
    """Get all CLI-Anything harnesses in a specific category."""
    return reg.filter_by_category(category, refresh)


@mcp.tool()
def cli_registry_stats(
    refresh: Annotated[bool, Field(description="Force refresh cache")] = False,
) -> dict:
    """Get stats about the CLI-Anything registry: total count, categories breakdown."""
    return reg.get_registry_stats(refresh)


# ── Install Tools ───────────────────────────────────────────────


@mcp.tool()
def cli_install(
    name: Annotated[
        str,
        Field(
            instructions="CLI harness name to install (e.g. 'blender', 'gimp', 'audacity')"
        ),
    ],
) -> dict:
    """Install a CLI-Anything harness from clianything.cc via pip."""
    return inst.install_cli(name)


@mcp.tool()
def cli_uninstall(
    name: Annotated[str, Field(description="CLI harness name to uninstall")],
) -> dict:
    """Uninstall a CLI-Anything harness."""
    return inst.uninstall_cli(name)


@mcp.tool()
def cli_list_installed() -> list:
    """List all currently installed CLI-Anything harnesses."""
    installed = []
    for cli in reg.list_clis():
        entry = cli.get("entry_point", f"cli-anything-{cli['name']}")
        if shutil.which(entry):
            installed.append(
                {
                    "name": cli["name"],
                    "display_name": cli.get("display_name", cli["name"]),
                    "entry_point": entry,
                    "description": cli.get("description", "")[:100],
                    "category": cli.get("category", ""),
                }
            )
    return installed


@mcp.tool()
def cli_is_installed(
    name: Annotated[str, Field(description="CLI harness name to check")],
) -> dict:
    """Check whether a CLI-Anything harness is installed."""
    entry = f"cli-anything-{name}"
    installed = shutil.which(entry) is not None
    return {
        "name": name,
        "installed": installed,
        "entry_point": entry if installed else None,
    }


# ── Run Tools ───────────────────────────────────────────────────


@mcp.tool()
def cli_run(
    cli_name: Annotated[
        str,
        Field(
            instructions="CLI harness to use (e.g. 'blender', 'gimp', 'audacity')"
        ),
    ],
    command: Annotated[
        str,
        Field(
            instructions=(
                "Command and subcommand to run "
                "(e.g. 'scene new --name MyScene', 'project list', 'layer add')"
            )
        ),
    ],
    timeout: Annotated[
        int, Field(description="Timeout in seconds", ge=1, le=300)
    ] = 30,
) -> dict:
    """
    Run any CLI-Anything command and get structured JSON output.

    Examples:
    - cli_run('blender', 'scene new --name MyScene --engine CYCLES')
    - cli_run('gimp', 'project new --width 1920 --height 1080')
    - cli_run('audacity', 'project list')
    - cli_run('libreoffice', 'document new --type writer')

    Must install the harness first with cli_install().
    """
    return runner.run_command(cli_name, command, use_json=True, timeout=timeout)


@mcp.tool()
def cli_help(
    cli_name: Annotated[str, Field(description="CLI harness name")],
) -> dict:
    """Get the full help output for a CLI-Anything harness."""
    return runner.get_help(cli_name)


@mcp.tool()
def cli_command_help(
    cli_name: Annotated[str, Field(description="CLI harness name")],
    command: Annotated[
        str,
        Field(
            instructions="Subcommand to get help for (e.g. 'scene', 'layer add')"
        ),
    ],
) -> dict:
    """Get help for a specific subcommand of a CLI-Anything harness."""
    return runner.get_command_help(cli_name, command)


# ── Session Tools ───────────────────────────────────────────────


@mcp.tool()
def session_create(
    cli_name: Annotated[
        str, Field(description="CLI harness to create a session for")
    ],
) -> dict:
    """Create a persistent REPL session for a CLI-Anything harness."""
    return sess_mod.create_session(cli_name)


@mcp.tool()
def session_send(
    session_id: Annotated[
        str, Field(description="Session ID from session_create()")
    ],
    command: Annotated[
        str, Field(description="Command to send to the session")
    ],
    timeout: Annotated[
        int, Field(description="Timeout in seconds", ge=1, le=120)
    ] = 30,
) -> dict:
    """Send a command to a persistent CLI-Anything REPL session."""
    return sess_mod.send_command(session_id, command, timeout)


@mcp.tool()
def session_info(
    session_id: Annotated[
        str, Field(description="Session ID to get info about")
    ],
) -> dict:
    """Get info about a CLI-Anything REPL session."""
    return sess_mod.get_session_info(session_id)


@mcp.tool()
def session_close(
    session_id: Annotated[str, Field(description="Session ID to close")],
) -> dict:
    """Close a CLI-Anything REPL session."""
    return sess_mod.close_session(session_id)


@mcp.tool()
def session_list() -> list:
    """List all active and closed CLI-Anything REPL sessions."""
    return sess_mod.list_sessions()


# ── Resources ───────────────────────────────────────────────────


@mcp.resource("clihub://registry/all")
def resource_registry() -> str:
    """Full CLI-Anything registry from clianything.cc."""
    return json.dumps(reg.list_clis(), indent=2)


@mcp.resource("clihub://registry/stats")
def resource_stats() -> str:
    """CLI-Anything registry statistics."""
    return json.dumps(reg.get_registry_stats(), indent=2)


@mcp.resource("clihub://installed/all")
def resource_installed() -> str:
    """All currently installed CLI-Anything harnesses."""
    installed = []
    for cli in reg.list_clis():
        entry = cli.get("entry_point", f"cli-anything-{cli['name']}")
        if shutil.which(entry):
            installed.append(cli["name"])
    return json.dumps({"installed": installed, "count": len(installed)}, indent=2)


# ── Prompts ─────────────────────────────────────────────────────


@mcp.prompt()
def discover_and_use_cli(task: str = "edit an image") -> str:
    return f"""You need to complete this task: {task}

Use the CLI-Hub MCP bridge to find and use the right CLI-Anything tool:

1. cli_search(query="relevant keyword") — find the right CLI
2. cli_info(name="chosen-cli") — verify it does what you need
3. cli_install(name="chosen-cli") — install it if not already installed
4. cli_help(cli_name="chosen-cli") — understand available commands
5. cli_run(cli_name="chosen-cli", command="subcommand --options") — execute
6. Repeat step 5 for each operation needed

The CLI-Anything registry has 50+ tools covering: image editing (gimp, krita, inkscape),
3D (blender, freecad), audio (audacity), video (kdenlive, shotcut), office (libreoffice),
AI (ollama, comfyui), web (browser, exa), devops (pm2, jumpserver), and more.

Each CLI supports --json output for machine-readable results."""


@mcp.prompt()
def blender_via_cli() -> str:
    return """Control Blender through the CLI-Anything bridge:

1. cli_install(name='blender')
2. cli_run('blender', 'scene new --name MyScene --engine CYCLES')
3. cli_run('blender', 'object add cube --name MyCube')
4. cli_run('blender', 'material create --name Red --color 1,0,0,1')
5. cli_run('blender', 'render execute /tmp/output.png')

Run the returned blender --background --python command to actually render.
"""


@mcp.prompt()
def workflow_image_editing() -> str:
    return """Edit images using CLI-Anything harnesses via the CLI-Hub bridge:

1. cli_install(name='gimp')
2. cli_run('gimp', 'project new --width 1920 --height 1080')
3. cli_run('gimp', 'layer add --name Background --type solid --color white')
4. cli_run('gimp', 'image export --path /tmp/output.png')

For vector graphics use inkscape, for RAW processing use darktable."""


@mcp.prompt()
def workflow_ai_tools() -> str:
    return """Use AI tools through CLI-Anything via the CLI-Hub bridge:

1. cli_install(name='ollama')
2. cli_run('ollama', 'model pull llama3.2')
3. cli_run('ollama', 'chat start --model llama3.2')

For image generation use comfyui. For audio synthesis use bark or tortoisetts."""


# ── Entry Point ─────────────────────────────────────────────────
if __name__ == "__main__":
    mcp.run()
