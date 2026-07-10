"""Godot node management."""
from typing import Optional

def add_node(scene: dict, node_type: str, name: Optional[str] = None,
             properties: Optional[dict] = None) -> dict:
    if not node_type:
        raise ValueError("node_type cannot be empty")
    root = scene.get("root", {})
    children = root.setdefault("children", [])
    idx = len(children)
    node = {
        "index": idx, "name": name or f"{node_type}{idx}",
        "type": node_type, "properties": properties or {},
        "children": [], "script": None, "groups": [],
    }
    children.append(node)
    return node

def remove_node(scene: dict, index: int) -> dict:
    children = scene.get("root", {}).get("children", [])
    if index < 0 or index >= len(children):
        raise IndexError(f"Node index {index} out of range")
    removed = children.pop(index)
    for i, n in enumerate(children):
        n["index"] = i
    return removed

def get_node(scene: dict, index: int) -> dict:
    children = scene.get("root", {}).get("children", [])
    if index < 0 or index >= len(children):
        raise IndexError(f"Node index {index} out of range")
    return children[index]

def list_nodes(scene: dict) -> list:
    return scene.get("root", {}).get("children", [])

def set_property(scene: dict, node_index: int, prop: str, value) -> dict:
    node = get_node(scene, node_index)
    node.setdefault("properties", {})[prop] = value
    return node

def attach_script(scene: dict, node_index: int, script_path: str) -> dict:
    node = get_node(scene, node_index)
    node["script"] = script_path
    return node

def add_to_group(scene: dict, node_index: int, group: str) -> dict:
    node = get_node(scene, node_index)
    if group not in node.setdefault("groups", []):
        node["groups"].append(group)
    return node

def rename_node(scene: dict, node_index: int, new_name: str) -> dict:
    if not new_name:
        raise ValueError("Name cannot be empty")
    node = get_node(scene, node_index)
    node["name"] = new_name
    return node
