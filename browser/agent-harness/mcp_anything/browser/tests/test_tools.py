"""Tests for Browser MCP server tools.

All tests operate on pure Python dict state — no real browser required.
"""
import pytest
from mcp_anything.browser.state import BrowserState
from mcp_anything.browser.core import page as page_mod
from mcp_anything.browser.core import elements as elem_mod
from mcp_anything.browser.core import forms as form_mod
from mcp_anything.browser.core import content as content_mod
from mcp_anything.browser.core import storage as storage_mod
from mcp_anything.browser.core import network as network_mod


# ═══════════════════════════════════════════════════════════════
# HELPERS
# ═══════════════════════════════════════════════════════════════

def fresh_state() -> dict:
    """Return a clean page state dict."""
    return {
        "current_url": "about:blank",
        "title": "",
        "history": [],
        "forward": [],
        "elements": [],
        "forms": [],
        "cookies": {},
        "local_storage": {},
        "session_storage": {},
        "network_log": [],
        "interceptors": [],
        "screenshots": [],
        "tables": {},
        "viewport": {"width": 1280, "height": 720},
    }


# ═══════════════════════════════════════════════════════════════
# BROWSERSTATE TESTS (1-15)
# ═══════════════════════════════════════════════════════════════

class TestBrowserState:
    def test_initial_url(self):
        """State starts at about:blank."""
        s = BrowserState()
        assert s.page["current_url"] == "about:blank"

    def test_snapshot_creates_entry(self):
        s = BrowserState()
        s.snapshot("test snapshot")
        assert len(s._undo_stack) == 1
        assert s._undo_stack[0]["desc"] == "test snapshot"

    def test_snapshot_clears_redo(self):
        s = BrowserState()
        s.snapshot("first")
        s.undo()
        s.snapshot("second")
        assert len(s._redo_stack) == 0

    def test_undo_restores_state(self):
        s = BrowserState()
        s.page["current_url"] = "https://before.com"
        s.snapshot("before navigate")
        s.page["current_url"] = "https://after.com"
        s.undo()
        assert s.page["current_url"] == "https://before.com"

    def test_undo_empty_raises(self):
        s = BrowserState()
        with pytest.raises(RuntimeError, match="Nothing to undo"):
            s.undo()

    def test_redo_restores_state(self):
        s = BrowserState()
        s.page["current_url"] = "https://original.com"
        s.snapshot("before change")
        s.page["current_url"] = "https://changed.com"
        s.undo()
        assert s.page["current_url"] == "https://original.com"
        s.redo()
        assert s.page["current_url"] == "https://changed.com"

    def test_redo_empty_raises(self):
        s = BrowserState()
        with pytest.raises(RuntimeError, match="Nothing to redo"):
            s.redo()

    def test_snapshot_stack_limit(self):
        s = BrowserState()
        for i in range(55):
            s.snapshot(f"step {i}")
        assert len(s._undo_stack) <= 50

    def test_status_fields(self):
        s = BrowserState()
        status = s.status()
        assert "current_url" in status
        assert "undo_levels" in status
        assert "redo_levels" in status
        assert "element_count" in status
        assert "cookie_count" in status

    def test_reset_clears_all(self):
        s = BrowserState()
        s.page["current_url"] = "https://example.com"
        s.page["cookies"]["auth"] = {"name": "auth", "value": "token123"}
        s.snapshot("before reset")
        s.reset()
        assert s.page["current_url"] == "about:blank"
        assert s.page["cookies"] == {}
        assert len(s._undo_stack) == 0

    def test_export_import_state(self):
        s = BrowserState()
        s.page["current_url"] = "https://test.com"
        s.page["title"] = "Test Page"
        exported = s.export_state()
        s2 = BrowserState()
        s2.import_state(exported)
        assert s2.page["current_url"] == "https://test.com"
        assert s2.page["title"] == "Test Page"

    def test_export_is_deep_copy(self):
        s = BrowserState()
        exported = s.export_state()
        exported["current_url"] = "mutated"
        assert s.page["current_url"] == "about:blank"

    def test_undo_redo_multiple(self):
        s = BrowserState()
        s.page["title"] = "A"
        s.snapshot("A")
        s.page["title"] = "B"
        s.snapshot("B")
        s.page["title"] = "C"
        s.undo()
        assert s.page["title"] == "B"
        s.undo()
        assert s.page["title"] == "A"
        s.redo()
        assert s.page["title"] == "B"

    def test_status_counts_elements(self):
        s = BrowserState()
        s.page["elements"].append({"selector": "#btn", "type": "button"})
        s.page["elements"].append({"selector": "#input", "type": "input"})
        assert s.status()["element_count"] == 2

    def test_status_counts_cookies(self):
        s = BrowserState()
        s.page["cookies"]["session"] = {"name": "session", "value": "abc"}
        assert s.status()["cookie_count"] == 1


# ═══════════════════════════════════════════════════════════════
# PAGE TESTS (16-32)
# ═══════════════════════════════════════════════════════════════

class TestPage:
    def test_navigate_sets_url(self):
        state = fresh_state()
        result = page_mod.navigate(state, "https://example.com")
        assert result["url"] == "https://example.com"
        assert state["current_url"] == "https://example.com"

    def test_navigate_adds_to_history(self):
        state = fresh_state()
        state["current_url"] = "https://first.com"
        page_mod.navigate(state, "https://second.com")
        assert "https://first.com" in state["history"]

    def test_navigate_clears_elements(self):
        state = fresh_state()
        state["elements"].append({"selector": "#old", "type": "div"})
        page_mod.navigate(state, "https://new.com")
        assert state["elements"] == []

    def test_navigate_clears_forms(self):
        state = fresh_state()
        state["forms"].append({"selector": "form"})
        page_mod.navigate(state, "https://new.com")
        assert state["forms"] == []

    def test_validate_url_adds_https(self):
        url = page_mod.validate_url("example.com")
        assert url.startswith("https://")

    def test_validate_url_keeps_http(self):
        url = page_mod.validate_url("http://example.com")
        assert url == "http://example.com"

    def test_validate_url_keeps_https(self):
        url = page_mod.validate_url("https://example.com")
        assert url == "https://example.com"

    def test_validate_url_empty_raises(self):
        with pytest.raises(ValueError, match="URL cannot be empty"):
            page_mod.validate_url("")

    def test_validate_url_file_scheme(self):
        url = page_mod.validate_url("file:///tmp/page.html")
        assert url == "file:///tmp/page.html"

    def test_go_back_restores_url(self):
        state = fresh_state()
        page_mod.navigate(state, "https://first.com")
        page_mod.navigate(state, "https://second.com")
        result = page_mod.go_back(state)
        assert result["url"] == "https://first.com"
        assert state["current_url"] == "https://first.com"

    def test_go_back_no_history_raises(self):
        state = fresh_state()
        with pytest.raises(RuntimeError, match="No history"):
            page_mod.go_back(state)

    def test_go_forward_restores_url(self):
        state = fresh_state()
        page_mod.navigate(state, "https://first.com")
        page_mod.navigate(state, "https://second.com")
        page_mod.go_back(state)
        result = page_mod.go_forward(state)
        assert result["url"] == "https://second.com"

    def test_go_forward_no_history_raises(self):
        state = fresh_state()
        with pytest.raises(RuntimeError, match="No forward history"):
            page_mod.go_forward(state)

    def test_refresh_updates_load_time(self):
        state = fresh_state()
        page_mod.navigate(state, "https://example.com")
        old_load = state.get("load_time", 0)
        result = page_mod.refresh(state)
        assert result["refreshed"] == "https://example.com"
        assert state["load_time"] >= old_load

    def test_refresh_no_page_raises(self):
        state = fresh_state()
        state["current_url"] = ""
        with pytest.raises(RuntimeError, match="No page loaded"):
            page_mod.refresh(state)

    def test_close_page_resets_to_blank(self):
        state = fresh_state()
        page_mod.navigate(state, "https://example.com")
        result = page_mod.close_page(state)
        assert state["current_url"] == "about:blank"
        assert result["closed"] == "https://example.com"

    def test_get_page_info_fields(self):
        state = fresh_state()
        page_mod.navigate(state, "https://example.com")
        info = page_mod.get_page_info(state)
        assert "url" in info
        assert "title" in info
        assert "history_count" in info
        assert "element_count" in info
        assert "form_count" in info

    def test_set_viewport(self):
        state = fresh_state()
        result = page_mod.set_viewport(state, 1920, 1080)
        assert state["viewport"]["width"] == 1920
        assert state["viewport"]["height"] == 1080
        assert result["viewport"]["width"] == 1920

    def test_set_viewport_invalid_raises(self):
        state = fresh_state()
        with pytest.raises(ValueError, match="must be positive"):
            page_mod.set_viewport(state, 0, 720)

    def test_set_title(self):
        state = fresh_state()
        result = page_mod.set_title(state, "My Page")
        assert state["title"] == "My Page"
        assert result["title"] == "My Page"

    def test_get_current_url_default(self):
        state = fresh_state()
        assert page_mod.get_current_url(state) == "about:blank"

    def test_history_count_in_page_info(self):
        state = fresh_state()
        # fresh_state starts at about:blank, so 3 navigates push 3 URLs to history
        page_mod.navigate(state, "https://a.com")
        page_mod.navigate(state, "https://b.com")
        page_mod.navigate(state, "https://c.com")
        info = page_mod.get_page_info(state)
        assert info["history_count"] == 3


# ═══════════════════════════════════════════════════════════════
# ELEMENT TESTS (33-55)
# ═══════════════════════════════════════════════════════════════

class TestElements:
    def test_register_element(self):
        state = fresh_state()
        elem = elem_mod.register_element(state, "#btn", "button", text="Click me")
        assert elem["selector"] == "#btn"
        assert elem["type"] == "button"
        assert elem["text"] == "Click me"

    def test_register_multiple_elements(self):
        state = fresh_state()
        elem_mod.register_element(state, "#a", "button")
        elem_mod.register_element(state, "#b", "input")
        elem_mod.register_element(state, "#c", "div")
        assert len(state["elements"]) == 3

    def test_find_element_by_selector(self):
        state = fresh_state()
        elem_mod.register_element(state, "#target", "button")
        found = elem_mod.find_element(state, "#target")
        assert found is not None
        assert found["selector"] == "#target"

    def test_find_element_not_found_returns_none(self):
        state = fresh_state()
        found = elem_mod.find_element(state, "#missing")
        assert found is None

    def test_find_elements_partial_match(self):
        state = fresh_state()
        elem_mod.register_element(state, "input[name='user']", "input")
        elem_mod.register_element(state, "input[name='pass']", "input")
        elem_mod.register_element(state, "button#submit", "button")
        results = elem_mod.find_elements(state, "input")
        assert len(results) == 2

    def test_click_element(self):
        state = fresh_state()
        elem_mod.register_element(state, "#btn", "button")
        result = elem_mod.click_element(state, "#btn")
        assert result["clicked"] == "#btn"
        assert len(state["click_log"]) == 1

    def test_click_element_not_found_raises(self):
        state = fresh_state()
        with pytest.raises(RuntimeError, match="Element not found"):
            elem_mod.click_element(state, "#missing")

    def test_click_disabled_element_raises(self):
        state = fresh_state()
        elem = elem_mod.register_element(state, "#disabled-btn", "button")
        elem["enabled"] = False
        with pytest.raises(RuntimeError, match="Element is disabled"):
            elem_mod.click_element(state, "#disabled-btn")

    def test_click_checkbox_toggles(self):
        state = fresh_state()
        elem_mod.register_element(state, "#chk", "checkbox")
        elem_mod.click_element(state, "#chk")
        elem = elem_mod.find_element(state, "#chk")
        assert elem["checked"] is True
        elem_mod.click_element(state, "#chk")
        assert elem["checked"] is False

    def test_fill_input(self):
        state = fresh_state()
        elem_mod.register_element(state, "#email", "input")
        result = elem_mod.fill_element(state, "#email", "test@example.com")
        assert result["value"] == "test@example.com"
        elem = elem_mod.find_element(state, "#email")
        assert elem["value"] == "test@example.com"

    def test_fill_textarea(self):
        state = fresh_state()
        elem_mod.register_element(state, "#message", "textarea")
        result = elem_mod.fill_element(state, "#message", "Hello world")
        assert result["value"] == "Hello world"

    def test_fill_non_input_raises(self):
        state = fresh_state()
        elem_mod.register_element(state, "#btn", "button")
        with pytest.raises(RuntimeError, match="Cannot fill"):
            elem_mod.fill_element(state, "#btn", "value")

    def test_fill_not_found_raises(self):
        state = fresh_state()
        with pytest.raises(RuntimeError, match="Element not found"):
            elem_mod.fill_element(state, "#ghost", "value")

    def test_get_text(self):
        state = fresh_state()
        elem_mod.register_element(state, "#heading", "div", text="Hello")
        text = elem_mod.get_text(state, "#heading")
        assert text == "Hello"

    def test_get_attribute(self):
        state = fresh_state()
        elem_mod.register_element(state, "a#link", "link", attrs={"href": "https://example.com"})
        href = elem_mod.get_attribute(state, "a#link", "href")
        assert href == "https://example.com"

    def test_get_attribute_missing_returns_none(self):
        state = fresh_state()
        elem_mod.register_element(state, "#el", "div")
        result = elem_mod.get_attribute(state, "#el", "data-nonexistent")
        assert result is None

    def test_set_attribute(self):
        state = fresh_state()
        elem_mod.register_element(state, "#el", "div")
        result = elem_mod.set_attribute(state, "#el", "data-id", "42")
        assert result["value"] == "42"
        assert elem_mod.get_attribute(state, "#el", "data-id") == "42"

    def test_select_option(self):
        state = fresh_state()
        elem_mod.register_element(state, "#country", "select", attrs={"options": ["US", "UK", "CA"]})
        result = elem_mod.select_option(state, "#country", "UK")
        assert result["selected"] == "UK"
        elem = elem_mod.find_element(state, "#country")
        assert elem["value"] == "UK"

    def test_select_option_invalid_raises(self):
        state = fresh_state()
        elem_mod.register_element(state, "#sel", "select", attrs={"options": ["a", "b"]})
        with pytest.raises(ValueError, match="Option"):
            elem_mod.select_option(state, "#sel", "z")

    def test_select_non_select_raises(self):
        state = fresh_state()
        elem_mod.register_element(state, "#inp", "input")
        with pytest.raises(RuntimeError, match="not a select"):
            elem_mod.select_option(state, "#inp", "val")

    def test_hover_element(self):
        state = fresh_state()
        elem_mod.register_element(state, "#menu", "div")
        result = elem_mod.hover_element(state, "#menu")
        assert result["hovered"] == "#menu"
        assert "#menu" in state["hover_log"]

    def test_scroll_to(self):
        state = fresh_state()
        elem_mod.register_element(state, "#footer", "div")
        result = elem_mod.scroll_to(state, "#footer")
        assert result["scrolled_to"] == "#footer"

    def test_is_visible_true(self):
        state = fresh_state()
        elem_mod.register_element(state, "#visible", "div")
        assert elem_mod.is_visible(state, "#visible") is True

    def test_is_visible_false(self):
        state = fresh_state()
        elem = elem_mod.register_element(state, "#hidden", "div")
        elem["visible"] = False
        assert elem_mod.is_visible(state, "#hidden") is False

    def test_is_visible_not_found_returns_false(self):
        state = fresh_state()
        assert elem_mod.is_visible(state, "#ghost") is False

    def test_count_elements(self):
        state = fresh_state()
        elem_mod.register_element(state, "li#item1", "div")
        elem_mod.register_element(state, "li#item2", "div")
        elem_mod.register_element(state, "li#item3", "div")
        elem_mod.register_element(state, "button#go", "button")
        count = elem_mod.count_elements(state, "li#item")
        assert count == 3


# ═══════════════════════════════════════════════════════════════
# FORM TESTS (56-72)
# ═══════════════════════════════════════════════════════════════

class TestForms:
    def test_register_form(self):
        state = fresh_state()
        form = form_mod.register_form(state, "form#login")
        assert form["selector"] == "form#login"
        assert form["submitted"] is False
        assert len(state["forms"]) == 1

    def test_register_form_with_initial_fields(self):
        state = fresh_state()
        form = form_mod.register_form(state, "form#signup", {"email": "a@b.com"})
        assert form["fields"]["email"] == "a@b.com"

    def test_fill_form(self):
        state = fresh_state()
        form_mod.register_form(state, "form#login")
        result = form_mod.fill_form(state, "form#login", {"username": "alice", "password": "secret"})
        assert "username" in result["filled_fields"]
        form = form_mod.get_form(state, "form#login")
        assert form["fields"]["username"] == "alice"

    def test_fill_form_not_found_raises(self):
        state = fresh_state()
        with pytest.raises(RuntimeError, match="Form not found"):
            form_mod.fill_form(state, "form#ghost", {"field": "value"})

    def test_submit_form(self):
        state = fresh_state()
        form_mod.register_form(state, "form#contact")
        form_mod.fill_form(state, "form#contact", {"msg": "Hello"})
        result = form_mod.submit_form(state, "form#contact")
        assert result["submitted"] == "form#contact"
        assert result["fields"]["msg"] == "Hello"
        form = form_mod.get_form(state, "form#contact")
        assert form["submitted"] is True

    def test_submit_form_logs_submission(self):
        state = fresh_state()
        form_mod.register_form(state, "form#log")
        form_mod.submit_form(state, "form#log")
        assert len(state["submit_log"]) == 1

    def test_submit_form_not_found_raises(self):
        state = fresh_state()
        with pytest.raises(RuntimeError, match="Form not found"):
            form_mod.submit_form(state, "form#missing")

    def test_get_form_values(self):
        state = fresh_state()
        form_mod.register_form(state, "form#q", {"a": "1", "b": "2"})
        values = form_mod.get_form_values(state, "form#q")
        assert values["a"] == "1"
        assert values["b"] == "2"

    def test_get_form_values_not_found_raises(self):
        state = fresh_state()
        with pytest.raises(RuntimeError, match="Form not found"):
            form_mod.get_form_values(state, "form#missing")

    def test_reset_form(self):
        state = fresh_state()
        form_mod.register_form(state, "form#r", {"x": "y"})
        form_mod.submit_form(state, "form#r")
        form_mod.reset_form(state, "form#r")
        form = form_mod.get_form(state, "form#r")
        assert form["fields"] == {}
        assert form["submitted"] is False

    def test_reset_form_not_found_raises(self):
        state = fresh_state()
        with pytest.raises(RuntimeError, match="Form not found"):
            form_mod.reset_form(state, "form#nope")

    def test_list_forms_empty(self):
        state = fresh_state()
        assert form_mod.list_forms(state) == []

    def test_list_forms_multiple(self):
        state = fresh_state()
        form_mod.register_form(state, "form#a")
        form_mod.register_form(state, "form#b")
        forms = form_mod.list_forms(state)
        assert len(forms) == 2

    def test_form_fill_updates_existing_fields(self):
        state = fresh_state()
        form_mod.register_form(state, "form#up", {"x": "old"})
        form_mod.fill_form(state, "form#up", {"x": "new", "y": "added"})
        values = form_mod.get_form_values(state, "form#up")
        assert values["x"] == "new"
        assert values["y"] == "added"

    def test_form_method_default_post(self):
        state = fresh_state()
        form_mod.register_form(state, "form#m")
        result = form_mod.submit_form(state, "form#m")
        assert result["method"] == "POST"


# ═══════════════════════════════════════════════════════════════
# CONTENT TESTS (73-83)
# ═══════════════════════════════════════════════════════════════

class TestContent:
    def test_set_page_content(self):
        state = fresh_state()
        result = content_mod.set_page_content(state, html="<h1>Hello</h1>", text="Hello")
        assert result["html_length"] == len("<h1>Hello</h1>")
        assert result["text_length"] == len("Hello")

    def test_get_html(self):
        state = fresh_state()
        content_mod.set_page_content(state, html="<p>Test</p>")
        assert content_mod.get_html(state) == "<p>Test</p>"

    def test_get_text(self):
        state = fresh_state()
        content_mod.set_page_content(state, text="Plain text here")
        assert content_mod.get_text(state) == "Plain text here"

    def test_extract_links(self):
        state = fresh_state()
        elem_mod.register_element(state, "a#home", "link", text="Home", attrs={"href": "/"})
        elem_mod.register_element(state, "a#about", "link", text="About", attrs={"href": "/about"})
        elem_mod.register_element(state, "#btn", "button", text="Click")
        links = content_mod.extract_links(state)
        assert len(links) == 2
        hrefs = [l["href"] for l in links]
        assert "/" in hrefs
        assert "/about" in hrefs

    def test_extract_links_empty(self):
        state = fresh_state()
        assert content_mod.extract_links(state) == []

    def test_register_and_extract_table(self):
        state = fresh_state()
        data = [
            {"name": "Alice", "age": "30"},
            {"name": "Bob", "age": "25"},
        ]
        content_mod.register_table(state, "table#users", data)
        rows = content_mod.extract_table(state, "table#users")
        assert len(rows) == 2
        assert rows[0]["name"] == "Alice"

    def test_extract_table_not_found_raises(self):
        state = fresh_state()
        with pytest.raises(RuntimeError, match="No table registered"):
            content_mod.extract_table(state, "table#missing")

    def test_take_screenshot(self):
        state = fresh_state()
        state["current_url"] = "https://example.com"
        result = content_mod.take_screenshot(state, "/tmp/snap.png")
        assert result["screenshot"] == "/tmp/snap.png"
        assert "/tmp/snap.png" in state["screenshots"]
        assert "playwright" in result["command"]

    def test_take_screenshot_records_url(self):
        state = fresh_state()
        state["current_url"] = "https://test.com"
        result = content_mod.take_screenshot(state)
        assert result["url"] == "https://test.com"

    def test_extract_metadata(self):
        state = fresh_state()
        state["current_url"] = "https://example.com"
        state["title"] = "Example"
        state["meta_description"] = "A great site"
        meta = content_mod.extract_metadata(state)
        assert meta["url"] == "https://example.com"
        assert meta["title"] == "Example"
        assert meta["description"] == "A great site"

    def test_extract_metadata_defaults(self):
        state = fresh_state()
        meta = content_mod.extract_metadata(state)
        assert meta["description"] == ""
        assert meta["keywords"] == ""


# ═══════════════════════════════════════════════════════════════
# STORAGE / COOKIE TESTS (84-100)
# ═══════════════════════════════════════════════════════════════

class TestStorage:
    # Cookies
    def test_set_cookie(self):
        state = fresh_state()
        cookie = storage_mod.set_cookie(state, "session", "abc123", domain="example.com")
        assert cookie["name"] == "session"
        assert cookie["value"] == "abc123"
        assert cookie["domain"] == "example.com"

    def test_get_cookie(self):
        state = fresh_state()
        storage_mod.set_cookie(state, "token", "xyz")
        cookie = storage_mod.get_cookie(state, "token")
        assert cookie["value"] == "xyz"

    def test_get_cookie_not_found(self):
        state = fresh_state()
        assert storage_mod.get_cookie(state, "missing") is None

    def test_delete_cookie(self):
        state = fresh_state()
        storage_mod.set_cookie(state, "del_me", "val")
        result = storage_mod.delete_cookie(state, "del_me")
        assert result["deleted"] == "del_me"
        assert storage_mod.get_cookie(state, "del_me") is None

    def test_delete_cookie_not_found_raises(self):
        state = fresh_state()
        with pytest.raises(KeyError, match="not found"):
            storage_mod.delete_cookie(state, "ghost")

    def test_list_cookies(self):
        state = fresh_state()
        storage_mod.set_cookie(state, "a", "1")
        storage_mod.set_cookie(state, "b", "2")
        cookies = storage_mod.list_cookies(state)
        assert len(cookies) == 2

    def test_clear_cookies(self):
        state = fresh_state()
        storage_mod.set_cookie(state, "a", "1")
        storage_mod.set_cookie(state, "b", "2")
        result = storage_mod.clear_cookies(state)
        assert result["cleared"] == 2
        assert storage_mod.list_cookies(state) == []

    def test_cookie_http_only_flag(self):
        state = fresh_state()
        cookie = storage_mod.set_cookie(state, "secure", "val", http_only=True, secure=True)
        assert cookie["httpOnly"] is True
        assert cookie["secure"] is True

    # localStorage
    def test_set_local_storage(self):
        state = fresh_state()
        result = storage_mod.set_local_storage(state, "theme", "dark")
        assert result["key"] == "theme"
        assert result["value"] == "dark"

    def test_get_local_storage(self):
        state = fresh_state()
        storage_mod.set_local_storage(state, "lang", "en")
        assert storage_mod.get_local_storage(state, "lang") == "en"

    def test_get_local_storage_not_found(self):
        state = fresh_state()
        assert storage_mod.get_local_storage(state, "missing") is None

    def test_remove_local_storage(self):
        state = fresh_state()
        storage_mod.set_local_storage(state, "rm_me", "bye")
        result = storage_mod.remove_local_storage(state, "rm_me")
        assert result["removed"] == "rm_me"
        assert storage_mod.get_local_storage(state, "rm_me") is None

    def test_remove_local_storage_not_found_raises(self):
        state = fresh_state()
        with pytest.raises(KeyError):
            storage_mod.remove_local_storage(state, "ghost")

    def test_list_local_storage(self):
        state = fresh_state()
        storage_mod.set_local_storage(state, "a", "1")
        storage_mod.set_local_storage(state, "b", "2")
        data = storage_mod.list_local_storage(state)
        assert data["a"] == "1"
        assert data["b"] == "2"

    def test_clear_local_storage(self):
        state = fresh_state()
        storage_mod.set_local_storage(state, "x", "1")
        storage_mod.set_local_storage(state, "y", "2")
        result = storage_mod.clear_local_storage(state)
        assert result["cleared"] == 2
        assert storage_mod.list_local_storage(state) == {}

    def test_set_session_storage(self):
        state = fresh_state()
        result = storage_mod.set_session_storage(state, "cart", "item1,item2")
        assert result["key"] == "cart"

    def test_get_session_storage(self):
        state = fresh_state()
        storage_mod.set_session_storage(state, "tab_id", "42")
        assert storage_mod.get_session_storage(state, "tab_id") == "42"


# ═══════════════════════════════════════════════════════════════
# NETWORK TESTS (101-115)
# ═══════════════════════════════════════════════════════════════

class TestNetwork:
    def test_add_interceptor(self):
        state = fresh_state()
        entry = network_mod.add_interceptor(state, "*/api/*")
        assert entry["pattern"] == "*/api/*"
        assert entry["hits"] == 0
        assert len(state["interceptors"]) == 1

    def test_add_interceptor_with_response(self):
        state = fresh_state()
        mock = {"status": 200, "body": '{"ok": true}'}
        entry = network_mod.add_interceptor(state, "*/mock/*", response=mock)
        assert entry["response"]["status"] == 200

    def test_remove_interceptor(self):
        state = fresh_state()
        network_mod.add_interceptor(state, "*/api/*")
        result = network_mod.remove_interceptor(state, "*/api/*")
        assert result["removed"] == "*/api/*"
        assert len(state["interceptors"]) == 0

    def test_remove_interceptor_not_found_raises(self):
        state = fresh_state()
        with pytest.raises(RuntimeError, match="Interceptor not found"):
            network_mod.remove_interceptor(state, "*/missing/*")

    def test_list_interceptors(self):
        state = fresh_state()
        network_mod.add_interceptor(state, "*/a/*")
        network_mod.add_interceptor(state, "*/b/*")
        interceptors = network_mod.list_interceptors(state)
        assert len(interceptors) == 2

    def test_log_request(self):
        state = fresh_state()
        entry = network_mod.log_request(state, "https://api.example.com/data", "GET", 200)
        assert entry["url"] == "https://api.example.com/data"
        assert entry["method"] == "GET"
        assert entry["status"] == 200
        assert "timestamp" in entry

    def test_get_network_log(self):
        state = fresh_state()
        network_mod.log_request(state, "https://a.com", "GET", 200)
        network_mod.log_request(state, "https://b.com", "POST", 201)
        log = network_mod.get_network_log(state)
        assert len(log) == 2

    def test_clear_network_log(self):
        state = fresh_state()
        network_mod.log_request(state, "https://a.com", "GET", 200)
        network_mod.log_request(state, "https://b.com", "GET", 404)
        result = network_mod.clear_network_log(state)
        assert result["cleared"] == 2
        assert network_mod.get_network_log(state) == []

    def test_get_response_code_default(self):
        state = fresh_state()
        assert network_mod.get_response_code(state) == 200

    def test_set_response_code(self):
        state = fresh_state()
        result = network_mod.set_response_code(state, 404)
        assert result["response_code"] == 404
        assert network_mod.get_response_code(state) == 404

    def test_wait_for_url(self):
        state = fresh_state()
        state["current_url"] = "https://example.com"
        result = network_mod.wait_for_url(state, "*/dashboard*")
        assert result["waiting_for"] == "*/dashboard*"
        assert result["current_url"] == "https://example.com"
        assert "playwright" in result["note"]

    def test_network_log_multiple_methods(self):
        state = fresh_state()
        network_mod.log_request(state, "https://api.com/login", "POST", 200)
        network_mod.log_request(state, "https://api.com/data", "GET", 200)
        network_mod.log_request(state, "https://api.com/item/1", "DELETE", 204)
        log = network_mod.get_network_log(state)
        methods = [e["method"] for e in log]
        assert "POST" in methods
        assert "DELETE" in methods

    def test_interceptor_keeps_multiple(self):
        state = fresh_state()
        network_mod.add_interceptor(state, "*/img/*")
        network_mod.add_interceptor(state, "*/font/*")
        network_mod.add_interceptor(state, "*/analytics/*")
        network_mod.remove_interceptor(state, "*/analytics/*")
        assert len(state["interceptors"]) == 2

    def test_network_log_empty_by_default(self):
        state = fresh_state()
        assert network_mod.get_network_log(state) == []

    def test_clear_empty_log(self):
        state = fresh_state()
        result = network_mod.clear_network_log(state)
        assert result["cleared"] == 0


# ═══════════════════════════════════════════════════════════════
# INTEGRATION / WORKFLOW TESTS (116-121)
# ═══════════════════════════════════════════════════════════════

class TestIntegration:
    def test_full_navigation_workflow(self):
        """Navigate -> inspect elements -> go back."""
        state = fresh_state()
        page_mod.navigate(state, "https://first.com")
        elem_mod.register_element(state, "#link", "link", attrs={"href": "/page2"})
        page_mod.navigate(state, "https://first.com/page2")
        page_mod.go_back(state)
        assert state["current_url"] == "https://first.com"

    def test_form_fill_and_submit_workflow(self):
        """Register form, fill fields, submit, verify log."""
        state = fresh_state()
        page_mod.navigate(state, "https://example.com/login")
        form_mod.register_form(state, "form#login")
        form_mod.fill_form(state, "form#login", {"email": "user@test.com", "password": "pass"})
        form_mod.submit_form(state, "form#login")
        assert state["submit_log"][0]["fields"]["email"] == "user@test.com"

    def test_cookie_and_storage_workflow(self):
        """Set cookie, set localStorage, verify both exist."""
        state = fresh_state()
        storage_mod.set_cookie(state, "session", "tok123")
        storage_mod.set_local_storage(state, "user", "alice")
        assert storage_mod.get_cookie(state, "session")["value"] == "tok123"
        assert storage_mod.get_local_storage(state, "user") == "alice"

    def test_undo_after_fill_workflow(self):
        """BrowserState undo restores element value to previous."""
        s = BrowserState()
        elem_mod.register_element(s.page, "#email", "input", value="")
        s.snapshot("before fill")
        elem_mod.fill_element(s.page, "#email", "new@example.com")
        assert elem_mod.find_element(s.page, "#email")["value"] == "new@example.com"
        s.undo()
        elem = elem_mod.find_element(s.page, "#email")
        assert elem["value"] == ""

    def test_screenshot_accumulates(self):
        """Multiple screenshots accumulate in state."""
        state = fresh_state()
        state["current_url"] = "https://x.com"
        content_mod.take_screenshot(state, "/tmp/a.png")
        content_mod.take_screenshot(state, "/tmp/b.png")
        content_mod.take_screenshot(state, "/tmp/c.png")
        assert len(state["screenshots"]) == 3

    def test_network_intercept_and_log(self):
        """Add interceptors and log requests independently."""
        state = fresh_state()
        network_mod.add_interceptor(state, "*/api/v1/*", {"status": 200, "body": "[]"})
        network_mod.log_request(state, "https://api.example.com/api/v1/users", "GET", 200)
        log = network_mod.get_network_log(state)
        interceptors = network_mod.list_interceptors(state)
        assert len(log) == 1
        assert len(interceptors) == 1
