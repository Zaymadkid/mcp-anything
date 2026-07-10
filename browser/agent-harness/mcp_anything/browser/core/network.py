"""Browser network operations."""
from typing import Optional
import time


def add_interceptor(state: dict, pattern: str, response: Optional[dict] = None) -> dict:
    interceptors = state.setdefault("interceptors", [])
    entry = {
        "pattern": pattern,
        "response": response,
        "hits": 0,
    }
    interceptors.append(entry)
    return entry


def remove_interceptor(state: dict, pattern: str) -> dict:
    interceptors = state.get("interceptors", [])
    for i, entry in enumerate(interceptors):
        if entry["pattern"] == pattern:
            interceptors.pop(i)
            return {"removed": pattern}
    raise RuntimeError(f"Interceptor not found: {pattern}")


def list_interceptors(state: dict) -> list:
    return state.get("interceptors", [])


def log_request(state: dict, url: str, method: str = "GET", status: int = 200) -> dict:
    log = state.setdefault("network_log", [])
    entry = {"url": url, "method": method, "status": status, "timestamp": time.time()}
    log.append(entry)
    return entry


def get_network_log(state: dict) -> list:
    return state.get("network_log", [])


def clear_network_log(state: dict) -> dict:
    count = len(state.get("network_log", []))
    state["network_log"] = []
    return {"cleared": count}


def wait_for_url(state: dict, url_pattern: str) -> dict:
    """Simulate waiting for a URL pattern (used in workflow generation)."""
    return {
        "waiting_for": url_pattern,
        "current_url": state.get("current_url"),
        "note": "Use playwright wait_for_url() in actual browser execution",
    }


def get_response_code(state: dict) -> int:
    return state.get("response_code", 200)


def set_response_code(state: dict, code: int) -> dict:
    state["response_code"] = code
    return {"response_code": code}
