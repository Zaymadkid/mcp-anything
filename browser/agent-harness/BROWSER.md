# Browser: MCP-Anything SOP

## Architecture

The Browser harness enables agents to control any website. The state is a Python dict — all page data (URL, elements, forms, cookies, storage, network logs) lives there. Actual Playwright execution is the separate runtime layer, like Blender's bpy scripts.

## State Model

Page state is stored in a JSON dict:
- `current_url` / `title` — current page identity
- `history` / `forward` — navigation history stacks
- `elements` — registered interactive elements (buttons, inputs, selects, links, etc.)
- `forms` — registered forms with field values and submission state
- `cookies` — session cookies (name/value/domain/path/flags)
- `local_storage` / `session_storage` — web storage key-value maps
- `network_log` — captured HTTP requests (url, method, status, timestamp)
- `interceptors` — URL patterns to mock or block
- `tables` — extracted table data (list of row dicts)
- `viewport` — browser window dimensions
- `screenshots` — list of screenshot paths taken

## Tool Groups

| Group | Tools |
|-------|-------|
| Page | page_navigate, page_go_back, page_go_forward, page_refresh, page_close, page_info, page_set_viewport, page_screenshot |
| Elements | element_click, element_fill, element_get_text, element_get_attribute, element_set_attribute, element_select_option, element_hover, element_scroll_to, element_is_visible, element_count |
| Forms | form_register, form_fill, form_submit, form_get_values, form_reset, form_list |
| Content | content_get_html, content_get_text, content_extract_links, content_extract_table, content_extract_metadata |
| Cookies | cookie_set, cookie_get, cookie_delete, cookie_list, cookie_clear |
| Storage | storage_set_local, storage_get_local, storage_remove_local, storage_list_local, storage_clear_local |
| Network | network_add_interceptor, network_remove_interceptor, network_get_log, network_clear_log |
| Session | session_undo, session_redo, session_status, session_reset |

## Resources

| URI | Content |
|-----|---------|
| `browser://page/current` | Current page info (URL, title, counts) as JSON |
| `browser://elements/all` | All registered page elements as JSON |
| `browser://cookies/all` | All session cookies as JSON |
| `browser://network/log` | Network request log as JSON |

## Prompts

- `web_scraping_workflow(target_url)` — full scrape workflow
- `form_automation_workflow(form_url)` — form filling and submission
- `login_workflow(login_url, username)` — site login with cookies

## Playwright Integration

This harness manages state as a dict. For actual browser control, use Playwright:

```python
from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    browser = p.chromium.launch()
    page = browser.new_page()
    page.goto("https://example.com")          # page_navigate equivalent
    page.fill("input#email", "user@test.com") # element_fill equivalent
    page.click("button#submit")               # element_click equivalent
    browser.close()
```

The MCP tools generate the state/intent; Playwright executes it.

## Installation

```bash
cd browser/agent-harness
pip install -e .
pip install playwright && playwright install chromium   # optional: actual browser
python -m mcp_anything.browser   # starts stdio MCP server
```

## Testing

```bash
cd browser/agent-harness
pip install -e . pytest
pytest mcp_anything/browser/tests/ -v   # 100+ tests, no browser required
```
