"""Browser element interaction."""
from typing import Optional

ELEMENT_TYPES = [
    "button", "input", "select", "textarea", "link", "image",
    "div", "span", "table", "form", "checkbox", "radio",
]


def register_element(
    state: dict,
    selector: str,
    element_type: str = "div",
    text: str = "",
    value: str = "",
    attrs: Optional[dict] = None,
) -> dict:
    """Register a simulated element for testing."""
    elements = state.setdefault("elements", [])
    idx = len(elements)
    elem = {
        "index": idx,
        "selector": selector,
        "type": element_type,
        "text": text,
        "value": value,
        "attrs": attrs or {},
        "visible": True,
        "enabled": True,
        "checked": False,
    }
    elements.append(elem)
    return elem


def find_element(state: dict, selector: str) -> Optional[dict]:
    for elem in state.get("elements", []):
        if elem["selector"] == selector:
            return elem
    return None


def find_elements(state: dict, selector: str) -> list:
    return [e for e in state.get("elements", []) if selector in e["selector"]]


def click_element(state: dict, selector: str) -> dict:
    elem = find_element(state, selector)
    if elem is None:
        raise RuntimeError(f"Element not found: {selector}")
    if not elem.get("enabled", True):
        raise RuntimeError(f"Element is disabled: {selector}")
    state.setdefault("click_log", []).append({"selector": selector, "type": elem["type"]})
    if elem["type"] == "checkbox":
        elem["checked"] = not elem.get("checked", False)
    return {"clicked": selector, "type": elem["type"]}


def fill_element(state: dict, selector: str, value: str) -> dict:
    elem = find_element(state, selector)
    if elem is None:
        raise RuntimeError(f"Element not found: {selector}")
    if elem["type"] not in ("input", "textarea"):
        raise RuntimeError(f"Cannot fill {elem['type']} element")
    elem["value"] = value
    return {"filled": selector, "value": value}


def get_text(state: dict, selector: str) -> str:
    elem = find_element(state, selector)
    if elem is None:
        raise RuntimeError(f"Element not found: {selector}")
    return elem.get("text", "")


def get_attribute(state: dict, selector: str, attribute: str) -> Optional[str]:
    elem = find_element(state, selector)
    if elem is None:
        raise RuntimeError(f"Element not found: {selector}")
    return elem.get("attrs", {}).get(attribute)


def set_attribute(state: dict, selector: str, attribute: str, value: str) -> dict:
    elem = find_element(state, selector)
    if elem is None:
        raise RuntimeError(f"Element not found: {selector}")
    elem.setdefault("attrs", {})[attribute] = value
    return {"selector": selector, "attribute": attribute, "value": value}


def select_option(state: dict, selector: str, value: str) -> dict:
    elem = find_element(state, selector)
    if elem is None:
        raise RuntimeError(f"Element not found: {selector}")
    if elem["type"] != "select":
        raise RuntimeError(f"Element is not a select: {selector}")
    options = elem.get("attrs", {}).get("options", [])
    if options and value not in options:
        raise ValueError(f"Option '{value}' not in {options}")
    elem["value"] = value
    return {"selected": value, "selector": selector}


def hover_element(state: dict, selector: str) -> dict:
    elem = find_element(state, selector)
    if elem is None:
        raise RuntimeError(f"Element not found: {selector}")
    state.setdefault("hover_log", []).append(selector)
    return {"hovered": selector}


def scroll_to(state: dict, selector: str) -> dict:
    elem = find_element(state, selector)
    if elem is None:
        raise RuntimeError(f"Element not found: {selector}")
    return {"scrolled_to": selector}


def is_visible(state: dict, selector: str) -> bool:
    elem = find_element(state, selector)
    if elem is None:
        return False
    return elem.get("visible", True)


def count_elements(state: dict, selector: str) -> int:
    return len(find_elements(state, selector))
