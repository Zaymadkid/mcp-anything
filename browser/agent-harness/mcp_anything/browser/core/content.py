"""Browser content extraction."""
from typing import Optional


def set_page_content(state: dict, html: str = "", text: str = "") -> dict:
    state["content_html"] = html
    state["content_text"] = text
    return {"content_set": True, "html_length": len(html), "text_length": len(text)}


def get_html(state: dict) -> str:
    return state.get("content_html", "")


def get_text(state: dict) -> str:
    return state.get("content_text", "")


def extract_links(state: dict) -> list:
    links = []
    for elem in state.get("elements", []):
        if elem.get("type") == "link":
            links.append({
                "text": elem.get("text", ""),
                "href": elem.get("attrs", {}).get("href", ""),
                "selector": elem.get("selector", ""),
            })
    return links


def extract_table(state: dict, selector: str) -> list:
    """Extract table data as list of row dicts."""
    tables = state.get("tables", {})
    if selector in tables:
        return tables[selector]
    raise RuntimeError(f"No table registered at: {selector}")


def register_table(state: dict, selector: str, data: list) -> dict:
    state.setdefault("tables", {})[selector] = data
    return {"registered": selector, "rows": len(data)}


def take_screenshot(state: dict, output_path: str = "/tmp/screenshot.png") -> dict:
    state.setdefault("screenshots", []).append(output_path)
    url = state.get("current_url", "about:blank")
    return {
        "screenshot": output_path,
        "url": url,
        "command": f"playwright screenshot --output {output_path}",
        "note": "Run playwright to capture actual screenshot",
    }


def extract_metadata(state: dict) -> dict:
    return {
        "url": state.get("current_url"),
        "title": state.get("title"),
        "description": state.get("meta_description", ""),
        "keywords": state.get("meta_keywords", ""),
    }
