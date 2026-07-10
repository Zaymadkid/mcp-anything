"""Unity C# script generation."""
import time
from typing import Optional

TEMPLATES = ["monobehaviour", "scriptableobject", "interface", "enum", "static", "singleton"]

def create_script(project: dict, class_name: str, namespace: str = "Game",
                  template: str = "monobehaviour") -> dict:
    if not class_name:
        raise ValueError("Class name cannot be empty")
    if template not in TEMPLATES:
        raise ValueError(f"Unknown template: {template}. Must be one of {TEMPLATES}")
    scripts = project.setdefault("scripts", [])
    idx = len(scripts)
    code = _generate(class_name, namespace, template)
    script = {
        "index": idx, "name": class_name, "namespace": namespace,
        "path": f"Assets/Scripts/{class_name}.cs",
        "template": template, "code": code, "created_at": time.time(),
    }
    scripts.append(script)
    return script

def _generate(class_name: str, namespace: str, template: str) -> str:
    if template == "monobehaviour":
        return f"""using UnityEngine;

namespace {namespace}
{{
    public class {class_name} : MonoBehaviour
    {{
        void Start() {{ }}
        void Update() {{ }}
    }}
}}
"""
    if template == "scriptableobject":
        return f"""using UnityEngine;

namespace {namespace}
{{
    [CreateAssetMenu(fileName = "New{class_name}", menuName = "{namespace}/{class_name}")]
    public class {class_name} : ScriptableObject {{ }}
}}
"""
    if template == "interface":
        return f"namespace {namespace}\n{{\n    public interface I{class_name}\n    {{\n    }}\n}}\n"
    if template == "enum":
        return f"namespace {namespace}\n{{\n    public enum {class_name}\n    {{\n        None,\n    }}\n}}\n"
    if template == "static":
        return f"namespace {namespace}\n{{\n    public static class {class_name}\n    {{\n    }}\n}}\n"
    if template == "singleton":
        return f"""using UnityEngine;

namespace {namespace}
{{
    public class {class_name} : MonoBehaviour
    {{
        public static {class_name} Instance {{ get; private set; }}
        void Awake()
        {{
            if (Instance == null) {{ Instance = this; DontDestroyOnLoad(gameObject); }}
            else Destroy(gameObject);
        }}
    }}
}}
"""
    return ""

def get_script(project: dict, index: int) -> dict:
    scripts = project.get("scripts", [])
    if index < 0 or index >= len(scripts):
        raise IndexError(f"Script index {index} out of range")
    return scripts[index]

def list_scripts(project: dict) -> list:
    return project.get("scripts", [])

def set_code(project: dict, index: int, code: str) -> dict:
    s = get_script(project, index)
    s["code"] = code
    return s

def remove_script(project: dict, index: int) -> dict:
    scripts = project.get("scripts", [])
    if index < 0 or index >= len(scripts):
        raise IndexError(f"Script index {index} out of range")
    removed = scripts.pop(index)
    for i, s in enumerate(scripts):
        s["index"] = i
    return removed
