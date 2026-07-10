"""Run CLI-Anything commands via subprocess and return structured output."""
import json
import shlex
import shutil
import subprocess
from typing import List, Optional


def get_entry_point(name: str) -> Optional[str]:
    """Get the entry point for a CLI-Anything harness."""
    entry = f"cli-anything-{name}"
    if shutil.which(entry):
        return entry
    # Try variations
    for variation in [
        f"cli-anything-{name.replace('_', '-')}",
        f"cli-anything-{name.replace('-', '_')}",
    ]:
        if shutil.which(variation):
            return variation
    return None


def run_command(
    cli_name: str,
    command: str,
    args: Optional[List[str]] = None,
    use_json: bool = True,
    timeout: int = 30,
) -> dict:
    """
    Run a CLI-Anything command and return structured output.

    Args:
        cli_name: The CLI harness name (e.g., 'blender', 'gimp')
        command: The subcommand to run (e.g., 'scene new', 'project list')
        args: Additional arguments
        use_json: Whether to add --json flag for machine-readable output
        timeout: Timeout in seconds

    Returns:
        dict with keys: stdout, stderr, return_code, parsed_json (if parseable)
    """
    entry = get_entry_point(cli_name)
    if not entry:
        raise RuntimeError(
            f"CLI '{cli_name}' is not installed. "
            f"Use cli_install('{cli_name}') to install it first."
        )

    cmd = [entry]
    if use_json:
        cmd.append("--json")

    # Split command into parts
    cmd_parts = shlex.split(command) if command else []
    cmd.extend(cmd_parts)
    if args:
        cmd.extend(args)

    try:
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=timeout,
        )
    except subprocess.TimeoutExpired:
        return {
            "stdout": "",
            "stderr": f"Command timed out after {timeout}s",
            "return_code": -1,
            "parsed_json": None,
            "error": "timeout",
            "command": " ".join(cmd),
        }
    except FileNotFoundError:
        return {
            "stdout": "",
            "stderr": f"Entry point not found: {entry}",
            "return_code": -1,
            "parsed_json": None,
            "error": "not_found",
            "command": " ".join(cmd),
        }

    # Try to parse JSON output
    parsed = None
    if result.stdout.strip():
        try:
            parsed = json.loads(result.stdout.strip())
        except json.JSONDecodeError:
            # Return raw stdout if not JSON
            parsed = {"raw": result.stdout.strip()}

    return {
        "stdout": result.stdout,
        "stderr": result.stderr,
        "return_code": result.returncode,
        "parsed_json": parsed,
        "success": result.returncode == 0,
        "command": " ".join(cmd),
    }


def get_help(cli_name: str) -> dict:
    """Get the --help output for a CLI-Anything harness."""
    entry = get_entry_point(cli_name)
    if not entry:
        raise RuntimeError(f"CLI '{cli_name}' is not installed.")

    result = subprocess.run(
        [entry, "--help"], capture_output=True, text=True, timeout=10
    )
    return {
        "cli": cli_name,
        "entry_point": entry,
        "help": result.stdout or result.stderr,
        "return_code": result.returncode,
    }


def get_command_help(cli_name: str, command: str) -> dict:
    """Get help for a specific subcommand."""
    entry = get_entry_point(cli_name)
    if not entry:
        raise RuntimeError(f"CLI '{cli_name}' is not installed.")

    parts = shlex.split(command)
    result = subprocess.run(
        [entry] + parts + ["--help"], capture_output=True, text=True, timeout=10
    )
    return {
        "cli": cli_name,
        "command": command,
        "help": result.stdout or result.stderr,
    }
