"""Godot GDScript management."""
import time
from typing import Optional

SCRIPT_TEMPLATES = ["default", "player_controller", "enemy", "singleton", "state_machine"]

def create_script(project: dict, name: str, extends: str = "Node2D",
                  template: str = "default") -> dict:
    if not name:
        raise ValueError("Script name cannot be empty")
    if template not in SCRIPT_TEMPLATES:
        raise ValueError(f"Unknown template: {template}. Must be one of {SCRIPT_TEMPLATES}")
    scripts = project.setdefault("scripts", [])
    idx = len(scripts)
    code = _get_template(extends, template, name)
    script = {
        "index": idx, "name": name, "path": f"res://scripts/{name}.gd",
        "extends": extends, "template": template, "code": code, "created_at": time.time(),
    }
    scripts.append(script)
    return script

def _get_template(extends: str, template: str, name: str) -> str:
    if template == "player_controller":
        return f"""extends {extends}

@export var speed: float = 200.0
@export var jump_velocity: float = -400.0

func _physics_process(delta: float) -> void:
\tif not is_on_floor():
\t\tvelocity.y += ProjectSettings.get_setting("physics/2d/default_gravity") * delta
\tif Input.is_action_just_pressed("ui_accept") and is_on_floor():
\t\tvelocity.y = jump_velocity
\tvar dir := Input.get_axis("ui_left", "ui_right")
\tvelocity.x = dir * speed if dir else move_toward(velocity.x, 0, speed)
\tmove_and_slide()
"""
    elif template == "enemy":
        return f"""extends {extends}

@export var health: int = 100
@export var speed: float = 100.0
signal died

func take_damage(amount: int) -> void:
\thealth -= amount
\tif health <= 0:
\t\temit_signal("died")
\t\tqueue_free()
"""
    elif template == "singleton":
        return f"""extends Node
# Add to Project > Project Settings > Globals as "{name}"
var data: Dictionary = {{}}
func save(key: String, value) -> void:
\tdata[key] = value
func load_data(key: String, default = null):
\treturn data.get(key, default)
"""
    elif template == "state_machine":
        return f"""extends {extends}

var state: String = "idle"
var states: Dictionary = {{}}

func _ready() -> void:
\tstates = {{"idle": _idle, "run": _run, "jump": _jump}}

func _physics_process(delta: float) -> void:
\tif states.has(state):
\t\tstates[state].call(delta)

func transition(new_state: String) -> void:
\tstate = new_state

func _idle(delta: float) -> void:
\tpass
func _run(delta: float) -> void:
\tpass
func _jump(delta: float) -> void:
\tpass
"""
    return f"""extends {extends}

func _ready() -> void:
\tpass

func _process(delta: float) -> void:
\tpass
"""

def get_script(project: dict, index: int) -> dict:
    scripts = project.get("scripts", [])
    if index < 0 or index >= len(scripts):
        raise IndexError(f"Script index {index} out of range")
    return scripts[index]

def list_scripts(project: dict) -> list:
    return project.get("scripts", [])

def set_code(project: dict, index: int, code: str) -> dict:
    script = get_script(project, index)
    script["code"] = code
    return script

def remove_script(project: dict, index: int) -> dict:
    scripts = project.get("scripts", [])
    if index < 0 or index >= len(scripts):
        raise IndexError(f"Script index {index} out of range")
    removed = scripts.pop(index)
    for i, s in enumerate(scripts):
        s["index"] = i
    return removed
