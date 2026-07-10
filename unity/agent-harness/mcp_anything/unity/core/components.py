"""Unity component management."""
from typing import Optional

BUILT_IN_COMPONENTS = [
    "Rigidbody", "Rigidbody2D", "BoxCollider", "SphereCollider", "CapsuleCollider",
    "MeshCollider", "BoxCollider2D", "CircleCollider2D", "AudioSource", "AudioListener",
    "Light", "Camera", "MeshRenderer", "MeshFilter", "SpriteRenderer",
    "Animator", "ParticleSystem", "NavMeshAgent", "CharacterController",
    "LineRenderer", "TrailRenderer",
]
UNIQUE_COMPONENTS = {"Rigidbody", "Rigidbody2D", "Camera", "AudioListener", "CharacterController"}

def _defaults(ct: str) -> dict:
    return {
        "Rigidbody": {"mass": 1.0, "drag": 0.0, "useGravity": True, "isKinematic": False},
        "AudioSource": {"volume": 1.0, "pitch": 1.0, "loop": False, "playOnAwake": False},
        "Light": {"type": "Directional", "intensity": 1.0},
        "Camera": {"fieldOfView": 60.0, "nearClipPlane": 0.3, "farClipPlane": 1000.0},
        "BoxCollider": {"isTrigger": False, "size": [1, 1, 1]},
        "SphereCollider": {"isTrigger": False, "radius": 0.5},
    }.get(ct, {})

def add_component(scene: dict, go_index: int, component_type: str,
                  settings: Optional[dict] = None) -> dict:
    from .gameobjects import get_gameobject
    go = get_gameobject(scene, go_index)
    components = go.setdefault("components", [])
    if component_type in UNIQUE_COMPONENTS:
        if any(c["type"] == component_type for c in components):
            raise ValueError(f"Cannot add duplicate {component_type}")
    comp = {"type": component_type, "enabled": True, "settings": settings or _defaults(component_type)}
    components.append(comp)
    return comp

def remove_component(scene: dict, go_index: int, component_type: str) -> dict:
    from .gameobjects import get_gameobject
    go = get_gameobject(scene, go_index)
    for i, c in enumerate(go.get("components", [])):
        if c["type"] == component_type:
            return go["components"].pop(i)
    raise KeyError(f"Component '{component_type}' not found")

def list_components(scene: dict, go_index: int) -> list:
    from .gameobjects import get_gameobject
    return get_gameobject(scene, go_index).get("components", [])

def configure_component(scene: dict, go_index: int, component_type: str, settings: dict) -> dict:
    from .gameobjects import get_gameobject
    go = get_gameobject(scene, go_index)
    for comp in go.get("components", []):
        if comp["type"] == component_type:
            comp.setdefault("settings", {}).update(settings)
            return comp
    raise KeyError(f"Component '{component_type}' not found")

def list_available() -> list:
    return BUILT_IN_COMPONENTS
