"""Browser page navigation and control."""
import time
from typing import Optional
from urllib.parse import urlparse

VALID_SCHEMES = ("http", "https", "file", "about", "data")


def validate_url(url: str) -> str:
    if not url:
        raise ValueError("URL cannot be empty")
    parsed = urlparse(url)
    if parsed.scheme not in VALID_SCHEMES:
        if not url.startswith("//"):
            url = "https://" + url
    return url


def navigate(state: dict, url: str) -> dict:
    url = validate_url(url)
    history = state.setdefault("history", [])
    if state.get("current_url"):
        history.append(state["current_url"])
    state["current_url"] = url
    state["title"] = ""
    state["content"] = ""
    state["elements"] = []
    state["forms"] = []
    state["load_time"] = time.time()
    return {"url": url, "navigated": True}


def get_current_url(state: dict) -> str:
    return state.get("current_url", "about:blank")


def get_title(state: dict) -> str:
    return state.get("title", "")


def set_title(state: dict, title: str) -> dict:
    state["title"] = title
    return {"title": title}


def go_back(state: dict) -> dict:
    history = state.get("history", [])
    if not history:
        raise RuntimeError("No history to go back to")
    prev_url = history.pop()
    forward = state.setdefault("forward", [])
    if state.get("current_url"):
        forward.append(state["current_url"])
    state["current_url"] = prev_url
    return {"url": prev_url, "history_remaining": len(history)}


def go_forward(state: dict) -> dict:
    forward = state.get("forward", [])
    if not forward:
        raise RuntimeError("No forward history")
    next_url = forward.pop()
    state.setdefault("history", []).append(state.get("current_url", ""))
    state["current_url"] = next_url
    return {"url": next_url}


def refresh(state: dict) -> dict:
    url = state.get("current_url")
    if not url:
        raise RuntimeError("No page loaded")
    state["load_time"] = time.time()
    return {"refreshed": url}


def close_page(state: dict) -> dict:
    url = state.get("current_url", "about:blank")
    state.clear()
    state.update({"current_url": "about:blank", "title": "", "history": [], "forward": []})
    return {"closed": url}


def get_page_info(state: dict) -> dict:
    return {
        "url": state.get("current_url", "about:blank"),
        "title": state.get("title", ""),
        "history_count": len(state.get("history", [])),
        "element_count": len(state.get("elements", [])),
        "form_count": len(state.get("forms", [])),
    }


def set_viewport(state: dict, width: int, height: int) -> dict:
    if width <= 0 or height <= 0:
        raise ValueError("Viewport dimensions must be positive")
    state["viewport"] = {"width": width, "height": height}
    return {"viewport": {"width": width, "height": height}}
