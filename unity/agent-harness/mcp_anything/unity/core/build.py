"""Unity build system."""
from typing import Optional

BUILD_TARGETS = ["StandaloneWindows64", "StandaloneLinux64", "StandaloneOSX", "Android", "iOS", "WebGL"]
BUILD_MODES = ["release", "development", "debug"]

def configure_build(project: dict, platform: str = "StandaloneWindows64",
                    mode: str = "release", output_path: str = "/tmp/unity_build") -> dict:
    if platform not in BUILD_TARGETS:
        raise ValueError(f"Unknown platform: {platform}. Must be one of {BUILD_TARGETS}")
    if mode not in BUILD_MODES:
        raise ValueError(f"Unknown mode: {mode}. Must be one of {BUILD_MODES}")
    project["build_settings"] = {
        "platform": platform, "mode": mode, "output_path": output_path,
        "scenes": [s["path"] for s in project.get("scenes", [])],
        "development_build": mode != "release",
    }
    return project["build_settings"]

def get_build_settings(project: dict) -> dict:
    return project.get("build_settings", {})

def generate_build_command(project: dict) -> dict:
    s = project.get("build_settings", {})
    return {
        "command": (f"Unity -batchmode -nographics -quit "
                    f"-buildTarget {s.get('platform','StandaloneWindows64')} "
                    f"-projectPath {project.get('path','/tmp/unity')} "
                    f"-executeMethod BuildScript.Build"),
        "platform": s.get("platform"),
        "note": "Requires Unity Editor and target platform module installed",
    }

def list_build_targets() -> list:
    return BUILD_TARGETS
