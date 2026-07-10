# MCP-Anything Browser Skill

## When to Use This Skill

Use when the user wants to:
- Control a website or web app via MCP
- Automate form filling, clicking, or navigation
- Scrape web content (links, tables, text, metadata)
- Manage browser cookies and localStorage
- Monitor or mock network requests
- Log in to a site automatically

## Harness Location

`browser/agent-harness/` — install with `pip install -e .`

## Key Design

**State is a dict.** All browser data (URL, elements, forms, cookies, network) lives in a Python dict. No real browser is needed for testing or state management. Playwright is the execution layer — it reads the state and performs real browser actions.

## Quick Workflow

```python
# 1. Navigate
page_navigate(url="https://example.com")

# 2. Interact with elements
element_fill(selector="input#email", value="user@example.com")
element_click(selector="button#submit")

# 3. Extract content
links = content_extract_links()
text = content_get_text()

# 4. Manage cookies
cookie_set(name="session", value="tok123", domain="example.com")

# 5. Undo mistakes
session_undo()
```

## Prompts Available

Start with a prompt to get a complete guided workflow:

- `web_scraping_workflow(target_url)` — Navigate → extract → screenshot
- `form_automation_workflow(form_url)` — Register → fill → submit
- `login_workflow(login_url, username)` — Fill credentials → click → verify cookies

## All Tools

**Page:** `page_navigate`, `page_go_back`, `page_go_forward`, `page_refresh`, `page_close`, `page_info`, `page_set_viewport`, `page_screenshot`

**Elements:** `element_click`, `element_fill`, `element_get_text`, `element_get_attribute`, `element_set_attribute`, `element_select_option`, `element_hover`, `element_scroll_to`, `element_is_visible`, `element_count`

**Forms:** `form_register`, `form_fill`, `form_submit`, `form_get_values`, `form_reset`, `form_list`

**Content:** `content_get_html`, `content_get_text`, `content_extract_links`, `content_extract_table`, `content_extract_metadata`

**Cookies:** `cookie_set`, `cookie_get`, `cookie_delete`, `cookie_list`, `cookie_clear`

**Storage:** `storage_set_local`, `storage_get_local`, `storage_remove_local`, `storage_list_local`, `storage_clear_local`

**Network:** `network_add_interceptor`, `network_remove_interceptor`, `network_get_log`, `network_clear_log`

**Session:** `session_undo`, `session_redo`, `session_status`, `session_reset`

## Advantages Over CLI-Anything Browser

- Full state management with undo/redo
- Rich form tracking (fill, submit, get_values, reset)
- Cookie and localStorage management
- Network log and request interception
- Table extraction and link extraction
- Resources for real-time state inspection
- 90+ pure Python tests (no browser required)
