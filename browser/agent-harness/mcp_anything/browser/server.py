"""
Browser MCP Server — Control any website via MCP protocol.

Run:
    python -m mcp_anything.browser
    python -m mcp_anything.browser.server

Install and run via Claude Desktop or OpenCode MCP config.
"""

from fastmcp import FastMCP
from typing import Optional, Annotated
from pydantic import Field
import json

from mcp_anything.browser.state import BrowserState
from mcp_anything.browser.core import page as page_mod
from mcp_anything.browser.core import elements as elem_mod
from mcp_anything.browser.core import forms as form_mod
from mcp_anything.browser.core import content as content_mod
from mcp_anything.browser.core import storage as storage_mod
from mcp_anything.browser.core import network as network_mod

# ── Server & State ──────────────────────────────────────────────
mcp = FastMCP(
    "Browser",
    version="1.0.0",
    instructions=(
        "Control any website via MCP — navigate pages, interact with elements, "
        "fill forms, manage cookies and storage, intercept network requests"
    ),
)
_state = BrowserState()


def _page() -> dict:
    """Return live page state dict."""
    return _state.page


# ═══════════════════════════════════════════════════════════════
# PAGE TOOLS
# ═══════════════════════════════════════════════════════════════

@mcp.tool()
def page_navigate(
    url: Annotated[str, Field(description="URL to navigate to (https:// prefix added if missing)")],
) -> dict:
    """Navigate to a URL. Clears elements and forms. Pushes current URL to history."""
    _state.snapshot(f"Navigate to {url}")
    return page_mod.navigate(_page(), url)


@mcp.tool()
def page_go_back() -> dict:
    """Go back to the previous page in history."""
    _state.snapshot("Go back")
    return page_mod.go_back(_page())


@mcp.tool()
def page_go_forward() -> dict:
    """Go forward in browser history."""
    _state.snapshot("Go forward")
    return page_mod.go_forward(_page())


@mcp.tool()
def page_refresh() -> dict:
    """Refresh the current page (updates load_time)."""
    return page_mod.refresh(_page())


@mcp.tool()
def page_close() -> dict:
    """Close the current page and reset page state to about:blank."""
    _state.snapshot("Close page")
    return page_mod.close_page(_page())


@mcp.tool()
def page_info() -> dict:
    """Get current page info: URL, title, history count, element count, form count."""
    return page_mod.get_page_info(_page())


@mcp.tool()
def page_set_viewport(
    width: Annotated[int, Field(description="Viewport width in pixels", ge=1)] = 1280,
    height: Annotated[int, Field(description="Viewport height in pixels", ge=1)] = 720,
) -> dict:
    """Set browser viewport dimensions."""
    return page_mod.set_viewport(_page(), width, height)


@mcp.tool()
def page_screenshot(
    output_path: Annotated[str, Field(description="Local path to save the screenshot PNG")] = "/tmp/screenshot.png",
) -> dict:
    """Take a screenshot of the current page. Returns command for actual capture."""
    return content_mod.take_screenshot(_page(), output_path)


# ═══════════════════════════════════════════════════════════════
# ELEMENT TOOLS
# ═══════════════════════════════════════════════════════════════

@mcp.tool()
def element_click(
    selector: Annotated[str, Field(description="CSS selector or element identifier")],
) -> dict:
    """Click an element. Toggles checkbox if element type is checkbox."""
    _state.snapshot(f"Click {selector}")
    return elem_mod.click_element(_page(), selector)


@mcp.tool()
def element_fill(
    selector: Annotated[str, Field(description="CSS selector for input or textarea")],
    value: Annotated[str, Field(description="Text value to enter")],
) -> dict:
    """Fill a text input or textarea with a value."""
    _state.snapshot(f"Fill {selector}")
    return elem_mod.fill_element(_page(), selector, value)


@mcp.tool()
def element_get_text(
    selector: Annotated[str, Field(description="CSS selector of the element")],
) -> str:
    """Get the text content of an element."""
    return elem_mod.get_text(_page(), selector)


@mcp.tool()
def element_get_attribute(
    selector: Annotated[str, Field(description="CSS selector of the element")],
    attribute: Annotated[str, Field(description="Attribute name (e.g. 'href', 'class', 'data-id')")],
) -> Optional[str]:
    """Get an HTML attribute value from an element."""
    return elem_mod.get_attribute(_page(), selector, attribute)


@mcp.tool()
def element_set_attribute(
    selector: Annotated[str, Field(description="CSS selector of the element")],
    attribute: Annotated[str, Field(description="Attribute name to set")],
    value: Annotated[str, Field(description="Attribute value to set")],
) -> dict:
    """Set an HTML attribute on an element."""
    _state.snapshot(f"Set attribute {attribute} on {selector}")
    return elem_mod.set_attribute(_page(), selector, attribute, value)


@mcp.tool()
def element_select_option(
    selector: Annotated[str, Field(description="CSS selector of a <select> element")],
    value: Annotated[str, Field(description="Option value to select")],
) -> dict:
    """Select an option in a <select> dropdown element."""
    _state.snapshot(f"Select option {value} in {selector}")
    return elem_mod.select_option(_page(), selector, value)


@mcp.tool()
def element_hover(
    selector: Annotated[str, Field(description="CSS selector of element to hover over")],
) -> dict:
    """Hover over an element (triggers hover/mouseover state)."""
    return elem_mod.hover_element(_page(), selector)


@mcp.tool()
def element_scroll_to(
    selector: Annotated[str, Field(description="CSS selector of element to scroll into view")],
) -> dict:
    """Scroll the page to bring an element into view."""
    return elem_mod.scroll_to(_page(), selector)


@mcp.tool()
def element_is_visible(
    selector: Annotated[str, Field(description="CSS selector to check")],
) -> bool:
    """Check whether an element is visible on the page."""
    return elem_mod.is_visible(_page(), selector)


@mcp.tool()
def element_count(
    selector: Annotated[str, Field(description="CSS selector pattern to count")],
) -> int:
    """Count how many elements match a selector pattern."""
    return elem_mod.count_elements(_page(), selector)


# ═══════════════════════════════════════════════════════════════
# FORM TOOLS
# ═══════════════════════════════════════════════════════════════

@mcp.tool()
def form_register(
    selector: Annotated[str, Field(description="CSS selector identifying the form")],
    fields: Annotated[Optional[dict], Field(description="Initial field values as key-value dict")] = None,
) -> dict:
    """Register a form in the state for tracking. Use before fill/submit."""
    return form_mod.register_form(_page(), selector, fields)


@mcp.tool()
def form_fill(
    selector: Annotated[str, Field(description="CSS selector of the form")],
    field_values: Annotated[dict, Field(description="Dict of field_name -> value pairs to fill")],
) -> dict:
    """Fill multiple fields in a registered form at once."""
    _state.snapshot(f"Fill form {selector}")
    return form_mod.fill_form(_page(), selector, field_values)


@mcp.tool()
def form_submit(
    selector: Annotated[str, Field(description="CSS selector of the form to submit")],
) -> dict:
    """Submit a registered form. Logs the submission with field values."""
    _state.snapshot(f"Submit form {selector}")
    return form_mod.submit_form(_page(), selector)


@mcp.tool()
def form_get_values(
    selector: Annotated[str, Field(description="CSS selector of the form")],
) -> dict:
    """Get all current field values from a registered form."""
    return form_mod.get_form_values(_page(), selector)


@mcp.tool()
def form_reset(
    selector: Annotated[str, Field(description="CSS selector of the form to reset")],
) -> dict:
    """Reset a form: clears all fields and marks it as not submitted."""
    _state.snapshot(f"Reset form {selector}")
    return form_mod.reset_form(_page(), selector)


@mcp.tool()
def form_list() -> list:
    """List all registered forms on the current page."""
    return form_mod.list_forms(_page())


# ═══════════════════════════════════════════════════════════════
# CONTENT TOOLS
# ═══════════════════════════════════════════════════════════════

@mcp.tool()
def content_get_html() -> str:
    """Get the full HTML source of the current page."""
    return content_mod.get_html(_page())


@mcp.tool()
def content_get_text() -> str:
    """Get the plain text content of the current page (no HTML tags)."""
    return content_mod.get_text(_page())


@mcp.tool()
def content_extract_links() -> list:
    """Extract all links (<a> elements) from the current page."""
    return content_mod.extract_links(_page())


@mcp.tool()
def content_extract_table(
    selector: Annotated[str, Field(description="CSS selector of the table element")],
) -> list:
    """Extract a table's data as a list of row dictionaries."""
    return content_mod.extract_table(_page(), selector)


@mcp.tool()
def content_extract_metadata() -> dict:
    """Extract page metadata: URL, title, meta description, keywords."""
    return content_mod.extract_metadata(_page())


# ═══════════════════════════════════════════════════════════════
# COOKIE TOOLS
# ═══════════════════════════════════════════════════════════════

@mcp.tool()
def cookie_set(
    name: Annotated[str, Field(description="Cookie name")],
    value: Annotated[str, Field(description="Cookie value")],
    domain: Annotated[str, Field(description="Cookie domain")] = "",
    path: Annotated[str, Field(description="Cookie path")] = "/",
    http_only: Annotated[bool, Field(description="Mark as HttpOnly")] = False,
    secure: Annotated[bool, Field(description="Mark as Secure")] = False,
) -> dict:
    """Set a cookie in the browser session."""
    return storage_mod.set_cookie(_page(), name, value, domain=domain,
                                   path=path, http_only=http_only, secure=secure)


@mcp.tool()
def cookie_get(
    name: Annotated[str, Field(description="Cookie name to retrieve")],
) -> Optional[dict]:
    """Get a cookie by name. Returns None if not found."""
    return storage_mod.get_cookie(_page(), name)


@mcp.tool()
def cookie_delete(
    name: Annotated[str, Field(description="Cookie name to delete")],
) -> dict:
    """Delete a cookie by name."""
    return storage_mod.delete_cookie(_page(), name)


@mcp.tool()
def cookie_list() -> list:
    """List all cookies in the current browser session."""
    return storage_mod.list_cookies(_page())


@mcp.tool()
def cookie_clear() -> dict:
    """Clear all cookies from the current browser session."""
    return storage_mod.clear_cookies(_page())


# ═══════════════════════════════════════════════════════════════
# LOCAL STORAGE TOOLS
# ═══════════════════════════════════════════════════════════════

@mcp.tool()
def storage_set_local(
    key: Annotated[str, Field(description="localStorage key")],
    value: Annotated[str, Field(description="localStorage value (string)")],
) -> dict:
    """Set a key-value pair in localStorage."""
    return storage_mod.set_local_storage(_page(), key, value)


@mcp.tool()
def storage_get_local(
    key: Annotated[str, Field(description="localStorage key to retrieve")],
) -> Optional[str]:
    """Get a value from localStorage by key."""
    return storage_mod.get_local_storage(_page(), key)


@mcp.tool()
def storage_remove_local(
    key: Annotated[str, Field(description="localStorage key to remove")],
) -> dict:
    """Remove a key from localStorage."""
    return storage_mod.remove_local_storage(_page(), key)


@mcp.tool()
def storage_list_local() -> dict:
    """List all localStorage key-value pairs."""
    return storage_mod.list_local_storage(_page())


@mcp.tool()
def storage_clear_local() -> dict:
    """Clear all localStorage data."""
    return storage_mod.clear_local_storage(_page())


# ═══════════════════════════════════════════════════════════════
# NETWORK TOOLS
# ═══════════════════════════════════════════════════════════════

@mcp.tool()
def network_add_interceptor(
    pattern: Annotated[str, Field(description="URL pattern to intercept (glob or regex string)")],
    response: Annotated[Optional[dict], Field(description="Mock response dict (status, body, headers)")] = None,
) -> dict:
    """Add a network request interceptor to mock or block URLs."""
    return network_mod.add_interceptor(_page(), pattern, response)


@mcp.tool()
def network_remove_interceptor(
    pattern: Annotated[str, Field(description="URL pattern of the interceptor to remove")],
) -> dict:
    """Remove a network request interceptor by pattern."""
    return network_mod.remove_interceptor(_page(), pattern)


@mcp.tool()
def network_get_log() -> list:
    """Get the network request log for the current page."""
    return network_mod.get_network_log(_page())


@mcp.tool()
def network_clear_log() -> dict:
    """Clear the network request log."""
    return network_mod.clear_network_log(_page())


# ═══════════════════════════════════════════════════════════════
# SESSION TOOLS
# ═══════════════════════════════════════════════════════════════

@mcp.tool()
def session_undo() -> dict:
    """Undo the last browser operation."""
    desc = _state.undo()
    return {"undone": desc, **_state.status()}


@mcp.tool()
def session_redo() -> dict:
    """Redo the last undone browser operation."""
    desc = _state.redo()
    return {"redone": desc, **_state.status()}


@mcp.tool()
def session_status() -> dict:
    """Get current session status: URL, title, element/form/cookie counts, undo/redo levels."""
    return _state.status()


@mcp.tool()
def session_reset() -> dict:
    """Reset the browser session to a clean state (about:blank, no cookies or storage)."""
    _state.reset()
    return {"reset": True, **_state.status()}


# ═══════════════════════════════════════════════════════════════
# RESOURCES
# ═══════════════════════════════════════════════════════════════

@mcp.resource("browser://page/current")
def resource_current_page() -> str:
    """Current page state as JSON (URL, title, viewport, history)."""
    return json.dumps(page_mod.get_page_info(_page()), indent=2)


@mcp.resource("browser://elements/all")
def resource_all_elements() -> str:
    """All registered elements on the current page as JSON."""
    return json.dumps(_page().get("elements", []), indent=2)


@mcp.resource("browser://cookies/all")
def resource_all_cookies() -> str:
    """All cookies in the current session as JSON."""
    return json.dumps(storage_mod.list_cookies(_page()), indent=2)


@mcp.resource("browser://network/log")
def resource_network_log() -> str:
    """Network request log for the current page as JSON."""
    return json.dumps(network_mod.get_network_log(_page()), indent=2)


# ═══════════════════════════════════════════════════════════════
# PROMPTS
# ═══════════════════════════════════════════════════════════════

@mcp.prompt()
def web_scraping_workflow(target_url: str = "https://example.com") -> str:
    """Guide the agent through a complete web scraping workflow."""
    return f"""You are controlling a browser via MCP tools. Complete this web scraping workflow:

1. Navigate: page_navigate(url="{target_url}")
2. Check page info: page_info()
3. Take a screenshot: page_screenshot(output_path="/tmp/scrape.png")
4. Extract all links: content_extract_links()
5. Get page text: content_get_text()
6. Extract metadata: content_extract_metadata()
7. If there is a table, extract it: content_extract_table(selector="table")
8. Log any interesting network requests: network_get_log()

Available tools: page_navigate, page_info, page_screenshot, page_go_back, page_go_forward,
element_click, element_get_text, element_get_attribute, element_count, element_is_visible,
content_get_html, content_get_text, content_extract_links, content_extract_table, content_extract_metadata,
cookie_list, storage_list_local, network_get_log, session_status
"""


@mcp.prompt()
def form_automation_workflow(form_url: str = "https://example.com/form") -> str:
    """Guide the agent through automating a web form."""
    return f"""You are filling out a web form via MCP browser tools. Follow this workflow:

1. Navigate to the form: page_navigate(url="{form_url}")
2. Register the form: form_register(selector="form#main")
3. Fill all fields: form_fill(selector="form#main", field_values={{"name": "Alice", "email": "alice@example.com"}})
4. Alternatively fill individual inputs: element_fill(selector="input[name='email']", value="alice@example.com")
5. Handle dropdowns: element_select_option(selector="select#country", value="US")
6. Handle checkboxes: element_click(selector="input[type='checkbox']")
7. Verify form values: form_get_values(selector="form#main")
8. Submit the form: form_submit(selector="form#main")
9. Check resulting URL: page_info()

Use session_undo() to undo any mistakes. Always use form_get_values() to verify before submitting.
"""


@mcp.prompt()
def login_workflow(
    login_url: str = "https://example.com/login",
    username: str = "user@example.com",
) -> str:
    """Guide the agent through a website login workflow."""
    return f"""You are logging into a website via MCP browser tools. Follow this workflow:

1. Navigate: page_navigate(url="{login_url}")
2. Wait for login form to appear, then fill username:
   element_fill(selector="input[type='email']", value="{username}")
3. Fill password (you will need to prompt the user for the password):
   element_fill(selector="input[type='password']", value="<PASSWORD>")
4. Click the login button:
   element_click(selector="button[type='submit']")
5. Verify login success by checking the URL changed: page_info()
6. Check for session cookies: cookie_list()
7. If needed, store the auth token in localStorage: storage_set_local(key="auth_token", value="<TOKEN>")

Security notes:
- Never log or expose passwords
- Use cookie_set() to inject existing session cookies instead of re-logging in
- Check for CSRF tokens with element_get_attribute(selector="input[name='_token']", attribute="value")
"""


# ── Entry Point ─────────────────────────────────────────────────
if __name__ == "__main__":
    mcp.run()
