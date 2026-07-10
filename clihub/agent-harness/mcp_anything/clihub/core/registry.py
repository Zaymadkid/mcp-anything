"""Fetch and cache the CLI-Anything registry from GitHub."""
import json
import time
import urllib.request
import os
from typing import Optional

REGISTRY_URL = "https://raw.githubusercontent.com/HKUDS/CLI-Anything/main/registry.json"
CACHE_FILE = os.path.join(
    os.path.expanduser("~"), ".cache", "mcp-anything", "clianything-registry.json"
)
CACHE_TTL = 3600  # 1 hour


def _load_cache() -> Optional[dict]:
    if not os.path.exists(CACHE_FILE):
        return None
    try:
        mtime = os.path.getmtime(CACHE_FILE)
        if time.time() - mtime > CACHE_TTL:
            return None
        with open(CACHE_FILE) as f:
            return json.load(f)
    except Exception:
        return None


def _save_cache(data: dict) -> None:
    os.makedirs(os.path.dirname(CACHE_FILE), exist_ok=True)
    with open(CACHE_FILE, "w") as f:
        json.dump(data, f)


def fetch_registry(refresh: bool = False) -> dict:
    """Fetch the CLI-Anything registry. Returns the full registry dict."""
    if not refresh:
        cached = _load_cache()
        if cached:
            return cached
    try:
        with urllib.request.urlopen(REGISTRY_URL, timeout=10) as resp:
            data = json.loads(resp.read())
        _save_cache(data)
        return data
    except Exception:
        cached = _load_cache()
        if cached:
            return cached
        # Return a minimal offline registry if network fails
        return {"meta": {"updated": "offline"}, "clis": []}


def list_clis(refresh: bool = False) -> list:
    """List all available CLI-Anything harnesses."""
    registry = fetch_registry(refresh)
    return registry.get("clis", [])


def search_clis(query: str, refresh: bool = False) -> list:
    """Search CLIs by name, description, or category."""
    q = query.lower()
    return [
        cli
        for cli in list_clis(refresh)
        if q in cli.get("name", "").lower()
        or q in cli.get("description", "").lower()
        or q in cli.get("category", "").lower()
        or q in cli.get("display_name", "").lower()
    ]


def get_cli_info(name: str, refresh: bool = False) -> Optional[dict]:
    """Get info about a specific CLI by name."""
    for cli in list_clis(refresh):
        if cli.get("name", "").lower() == name.lower():
            return cli
    return None


def list_categories(refresh: bool = False) -> list:
    """List all unique categories."""
    cats: set = set()
    for cli in list_clis(refresh):
        cat = cli.get("category", "other")
        if cat:
            cats.add(cat)
    return sorted(cats)


def filter_by_category(category: str, refresh: bool = False) -> list:
    """Filter CLIs by category."""
    return [
        c
        for c in list_clis(refresh)
        if c.get("category", "").lower() == category.lower()
    ]


def get_registry_stats(refresh: bool = False) -> dict:
    """Get stats about the registry."""
    clis = list_clis(refresh)
    cats: dict = {}
    for cli in clis:
        cat = cli.get("category", "other")
        cats[cat] = cats.get(cat, 0) + 1
    return {
        "total": len(clis),
        "categories": cats,
        "source": "https://clianything.cc",
        "registry_url": REGISTRY_URL,
    }
