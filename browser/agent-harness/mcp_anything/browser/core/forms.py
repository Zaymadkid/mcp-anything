"""Browser form operations."""
from typing import Optional


def register_form(state: dict, selector: str, fields: Optional[dict] = None) -> dict:
    forms = state.setdefault("forms", [])
    idx = len(forms)
    form = {
        "index": idx,
        "selector": selector,
        "fields": fields or {},
        "submitted": False,
        "submit_url": None,
        "method": "POST",
    }
    forms.append(form)
    return form


def get_form(state: dict, selector: str) -> Optional[dict]:
    for form in state.get("forms", []):
        if form["selector"] == selector:
            return form
    return None


def fill_form(state: dict, selector: str, field_values: dict) -> dict:
    form = get_form(state, selector)
    if form is None:
        raise RuntimeError(f"Form not found: {selector}")
    form["fields"].update(field_values)
    return {"form": selector, "filled_fields": list(field_values.keys())}


def submit_form(state: dict, selector: str) -> dict:
    form = get_form(state, selector)
    if form is None:
        raise RuntimeError(f"Form not found: {selector}")
    form["submitted"] = True
    state.setdefault("submit_log", []).append({
        "form": selector,
        "fields": form["fields"],
        "method": form.get("method", "POST"),
    })
    return {
        "submitted": selector,
        "fields": form["fields"],
        "method": form.get("method", "POST"),
    }


def get_form_values(state: dict, selector: str) -> dict:
    form = get_form(state, selector)
    if form is None:
        raise RuntimeError(f"Form not found: {selector}")
    return form["fields"]


def reset_form(state: dict, selector: str) -> dict:
    form = get_form(state, selector)
    if form is None:
        raise RuntimeError(f"Form not found: {selector}")
    form["fields"] = {}
    form["submitted"] = False
    return {"reset": selector}


def list_forms(state: dict) -> list:
    return state.get("forms", [])
