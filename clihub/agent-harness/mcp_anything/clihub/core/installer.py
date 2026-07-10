"""Install and manage CLI-Anything harnesses."""
import subprocess
import sys
import shutil
from typing import Optional

from mcp_anything.clihub.core.registry import get_cli_info, list_clis


def is_installed(entry_point: str) -> bool:
    """Check if a CLI-Anything harness is installed (entry point on PATH)."""
    return shutil.which(entry_point) is not None


def install_cli(name: str, refresh: bool = False) -> dict:
    """Install a CLI-Anything harness via pip."""
    info = get_cli_info(name, refresh)
    if not info:
        raise ValueError(
            f"CLI '{name}' not found in registry. Use list_clis() to browse."
        )

    install_cmd = info.get("install_cmd", "")
    if not install_cmd:
        raise RuntimeError(f"No install command for '{name}'")

    entry_point = info.get("entry_point", f"cli-anything-{name}")
    already_installed = is_installed(entry_point)

    if already_installed:
        return {
            "name": name,
            "status": "already_installed",
            "entry_point": entry_point,
            "install_cmd": install_cmd,
        }

    # Run the install command
    if install_cmd.startswith("pip install"):
        parts = install_cmd.split()
        result = subprocess.run(
            [sys.executable, "-m", "pip"] + parts[2:],
            capture_output=True,
            text=True,
            timeout=120,
        )
    else:
        result = subprocess.run(
            install_cmd, shell=True, capture_output=True, text=True, timeout=120
        )

    success = result.returncode == 0
    return {
        "name": name,
        "status": "installed" if success else "failed",
        "entry_point": entry_point,
        "install_cmd": install_cmd,
        "stdout": result.stdout[-500:] if result.stdout else "",
        "stderr": result.stderr[-500:] if result.stderr else "",
        "return_code": result.returncode,
    }


def uninstall_cli(name: str) -> dict:
    """Uninstall a CLI-Anything harness."""
    info = get_cli_info(name)
    if info:
        raw = info.get("install_cmd", "").replace("pip install ", "").strip()
        package = raw.split()[0] if raw else f"cli-anything-{name}"
    else:
        package = f"cli-anything-{name}"

    result = subprocess.run(
        [sys.executable, "-m", "pip", "uninstall", "-y", package],
        capture_output=True,
        text=True,
        timeout=60,
    )
    return {
        "name": name,
        "status": "uninstalled" if result.returncode == 0 else "failed",
        "package": package,
        "return_code": result.returncode,
    }


def list_installed(refresh: bool = False) -> list:
    """List all installed CLI-Anything harnesses."""
    installed = []
    for cli in list_clis(refresh):
        entry = cli.get("entry_point", f"cli-anything-{cli['name']}")
        if is_installed(entry):
            installed.append(
                {
                    "name": cli["name"],
                    "display_name": cli.get("display_name", cli["name"]),
                    "entry_point": entry,
                    "description": cli.get("description", ""),
                    "category": cli.get("category", ""),
                }
            )
    return installed
