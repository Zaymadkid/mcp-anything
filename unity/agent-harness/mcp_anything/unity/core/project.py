"""Unity project management."""
import time
from typing import Optional

RENDER_PIPELINES = ["builtin", "urp", "hdrp"]
PLATFORMS = ["StandaloneWindows64", "StandaloneLinux64", "StandaloneOSX", "Android", "iOS", "WebGL"]

def create_project(name: str, path: str = "/tmp/unity_project",
                   unity_version: str = "2022.3", render_pipeline: str = "urp") -> dict:
    if not name:
        raise ValueError("Project name cannot be empty")
    if render_pipeline not in RENDER_PIPELINES:
        raise ValueError(f"Unknown render pipeline: {render_pipeline}. Must be one of {RENDER_PIPELINES}")
    return {
        "name": name, "path": path, "unity_version": unity_version,
        "render_pipeline": render_pipeline, "created_at": time.time(),
        "scenes": [], "scripts": [], "packages": [],
        "build_settings": {"platform": "StandaloneWindows64", "scenes": [], "mode": "release"},
        "player_settings": {"productName": name, "companyName": "My Company", "version": "0.1.0"},
    }

def get_project_info(project: dict) -> dict:
    return {
        "name": project.get("name"), "unity_version": project.get("unity_version"),
        "render_pipeline": project.get("render_pipeline"),
        "scene_count": len(project.get("scenes", [])),
        "script_count": len(project.get("scripts", [])),
        "package_count": len(project.get("packages", [])),
    }

def add_package(project: dict, package_name: str, version: str = "latest") -> dict:
    packages = project.setdefault("packages", [])
    for p in packages:
        if p["name"] == package_name:
            p["version"] = version
            return p
    pkg = {"name": package_name, "version": version}
    packages.append(pkg)
    return pkg

def list_packages(project: dict) -> list:
    return project.get("packages", [])

def update_player_setting(project: dict, key: str, value) -> dict:
    project.setdefault("player_settings", {})[key] = value
    return {"key": key, "value": value}
