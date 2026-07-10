"""Browser storage operations (cookies, localStorage, sessionStorage)."""
from typing import Optional
import time


def set_cookie(
    state: dict,
    name: str,
    value: str,
    domain: str = "",
    path: str = "/",
    expires: Optional[float] = None,
    http_only: bool = False,
    secure: bool = False,
) -> dict:
    cookies = state.setdefault("cookies", {})
    cookies[name] = {
        "name": name,
        "value": value,
        "domain": domain,
        "path": path,
        "expires": expires,
        "httpOnly": http_only,
        "secure": secure,
    }
    return cookies[name]


def get_cookie(state: dict, name: str) -> Optional[dict]:
    return state.get("cookies", {}).get(name)


def delete_cookie(state: dict, name: str) -> dict:
    cookies = state.get("cookies", {})
    if name not in cookies:
        raise KeyError(f"Cookie '{name}' not found")
    removed = cookies.pop(name)
    return {"deleted": name, "value": removed["value"]}


def list_cookies(state: dict) -> list:
    return list(state.get("cookies", {}).values())


def clear_cookies(state: dict) -> dict:
    count = len(state.get("cookies", {}))
    state["cookies"] = {}
    return {"cleared": count}


def set_local_storage(state: dict, key: str, value: str) -> dict:
    state.setdefault("local_storage", {})[key] = value
    return {"key": key, "value": value}


def get_local_storage(state: dict, key: str) -> Optional[str]:
    return state.get("local_storage", {}).get(key)


def remove_local_storage(state: dict, key: str) -> dict:
    storage = state.get("local_storage", {})
    if key not in storage:
        raise KeyError(f"Key '{key}' not in localStorage")
    storage.pop(key)
    return {"removed": key}


def list_local_storage(state: dict) -> dict:
    return dict(state.get("local_storage", {}))


def clear_local_storage(state: dict) -> dict:
    count = len(state.get("local_storage", {}))
    state["local_storage"] = {}
    return {"cleared": count}


def set_session_storage(state: dict, key: str, value: str) -> dict:
    state.setdefault("session_storage", {})[key] = value
    return {"key": key, "value": value}


def get_session_storage(state: dict, key: str) -> Optional[str]:
    return state.get("session_storage", {}).get(key)


def remove_session_storage(state: dict, key: str) -> dict:
    storage = state.get("session_storage", {})
    if key not in storage:
        raise KeyError(f"Key '{key}' not in sessionStorage")
    storage.pop(key)
    return {"removed": key}


def list_session_storage(state: dict) -> dict:
    return dict(state.get("session_storage", {}))


def clear_session_storage(state: dict) -> dict:
    count = len(state.get("session_storage", {}))
    state["session_storage"] = {}
    return {"cleared": count}
