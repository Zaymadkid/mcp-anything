"""Tests for Inkscape/SVG MCP server tools — 80+ tests."""
import pytest
from mcp_anything.inkscape.state import InkscapeState
from mcp_anything.inkscape.core import document as doc_mod
from mcp_anything.inkscape.core import elements as elem_mod
from mcp_anything.inkscape.core import transform as transform_mod
from mcp_anything.inkscape.core import style as style_mod
from mcp_anything.inkscape.core import export as export_mod


# ────────────────────────────────────────────────────────────────
# Helpers
# ────────────────────────────────────────────────────────────────

def fresh_doc(**kwargs) -> dict:
    return doc_mod.create_document(**kwargs)


def doc_with_rect(**kwargs) -> dict:
    d = fresh_doc()
    elem_mod.add_rect(d, **kwargs)
    return d


def doc_with_elements(n: int = 3) -> dict:
    d = fresh_doc()
    for i in range(n):
        elem_mod.add_rect(d, x=i * 10, y=i * 10, width=50, height=50)
    return d


# ════════════════════════════════════════════════════════════════
# InkscapeState Tests
# ════════════════════════════════════════════════════════════════

class TestInkscapeState:
    def test_initial_status(self):
        state = InkscapeState()
        s = state.status()
        assert s["has_doc"] is False
        assert s["undo_levels"] == 0
        assert s["redo_levels"] == 0

    def test_set_doc(self):
        state = InkscapeState()
        state.set_doc(fresh_doc())
        assert state.has_doc() is True

    def test_snapshot_undo(self):
        state = InkscapeState()
        doc = fresh_doc()
        state.set_doc(doc)
        state.snapshot("before add")
        elem_mod.add_rect(state.doc)
        assert len(state.doc["elements"]) == 1
        state.undo()
        assert len(state.doc["elements"]) == 0

    def test_undo_empty_raises(self):
        state = InkscapeState()
        with pytest.raises(RuntimeError, match="Nothing to undo"):
            state.undo()

    def test_redo_empty_raises(self):
        state = InkscapeState()
        with pytest.raises(RuntimeError, match="Nothing to redo"):
            state.redo()

    def test_redo_after_undo(self):
        state = InkscapeState()
        doc = fresh_doc()
        state.set_doc(doc)
        state.snapshot("before")
        elem_mod.add_rect(state.doc)
        state.undo()
        assert len(state.doc["elements"]) == 0
        state.redo()
        assert len(state.doc["elements"]) == 1

    def test_snapshot_clears_redo(self):
        state = InkscapeState()
        state.set_doc(fresh_doc())
        state.snapshot("s1")
        elem_mod.add_rect(state.doc)
        state.undo()
        state.snapshot("s2")  # new snapshot clears redo
        with pytest.raises(RuntimeError, match="Nothing to redo"):
            state.redo()

    def test_multiple_undos(self):
        state = InkscapeState()
        state.set_doc(fresh_doc())
        state.snapshot("a"); elem_mod.add_rect(state.doc)
        state.snapshot("b"); elem_mod.add_circle(state.doc)
        assert len(state.doc["elements"]) == 2
        state.undo()
        assert len(state.doc["elements"]) == 1
        state.undo()
        assert len(state.doc["elements"]) == 0

    def test_save_no_path_raises(self):
        state = InkscapeState()
        state.set_doc(fresh_doc())
        with pytest.raises(RuntimeError, match="No save path"):
            state.save()

    def test_modified_flag(self):
        state = InkscapeState()
        state.set_doc(fresh_doc())
        assert state.status()["modified"] is False
        state.snapshot("change")
        assert state.status()["modified"] is True

    def test_status_undo_count(self):
        state = InkscapeState()
        state.set_doc(fresh_doc())
        state.snapshot("x")
        state.snapshot("y")
        assert state.status()["undo_levels"] == 2


# ════════════════════════════════════════════════════════════════
# Document Tests
# ════════════════════════════════════════════════════════════════

class TestDocument:
    def test_create_document_defaults(self):
        d = doc_mod.create_document()
        assert d["width"] == 800.0
        assert d["height"] == 600.0
        assert d["units"] == "px"
        assert d["elements"] == []

    def test_create_document_custom(self):
        d = doc_mod.create_document(width=1920, height=1080, units="px", name="HD")
        assert d["name"] == "HD"
        assert d["width"] == 1920
        assert d["height"] == 1080

    def test_create_document_invalid_units(self):
        with pytest.raises(ValueError, match="Unknown units"):
            doc_mod.create_document(units="furlongs")

    def test_create_document_all_valid_units(self):
        for u in doc_mod.UNITS:
            d = doc_mod.create_document(units=u)
            assert d["units"] == u

    def test_create_document_zero_width_raises(self):
        with pytest.raises(ValueError, match="must be positive"):
            doc_mod.create_document(width=0, height=600)

    def test_create_document_negative_dims_raises(self):
        with pytest.raises(ValueError, match="must be positive"):
            doc_mod.create_document(width=100, height=-1)

    def test_create_document_has_viewbox(self):
        d = doc_mod.create_document(width=400, height=300)
        assert d["viewBox"] == "0 0 400 300"

    def test_get_document_info(self):
        d = doc_mod.create_document(width=640, height=480, name="Test")
        info = doc_mod.get_document_info(d)
        assert info["name"] == "Test"
        assert info["width"] == 640
        assert info["height"] == 480
        assert info["element_count"] == 0

    def test_get_document_info_element_count(self):
        d = fresh_doc()
        elem_mod.add_rect(d)
        elem_mod.add_circle(d)
        info = doc_mod.get_document_info(d)
        assert info["element_count"] == 2

    def test_set_canvas(self):
        d = fresh_doc()
        result = doc_mod.set_canvas(d, 1920, 1080)
        assert d["width"] == 1920
        assert d["height"] == 1080
        assert "1920" in d["viewBox"]

    def test_set_canvas_invalid_raises(self):
        d = fresh_doc()
        with pytest.raises(ValueError, match="must be positive"):
            doc_mod.set_canvas(d, 0, 600)

    def test_set_viewbox(self):
        d = fresh_doc()
        result = doc_mod.set_viewbox(d, -50, -50, 900, 700)
        assert d["viewBox"] == "-50 -50 900 700"

    def test_list_elements_empty(self):
        d = fresh_doc()
        assert doc_mod.list_elements(d) == []

    def test_list_elements(self):
        d = fresh_doc()
        elem_mod.add_rect(d)
        elem_mod.add_circle(d)
        lst = doc_mod.list_elements(d)
        assert len(lst) == 2

    def test_get_element(self):
        d = doc_with_rect(x=5, y=10)
        elem = doc_mod.get_element(d, 0)
        assert elem["x"] == 5
        assert elem["y"] == 10

    def test_get_element_out_of_range_raises(self):
        d = fresh_doc()
        with pytest.raises(IndexError):
            doc_mod.get_element(d, 0)

    def test_remove_element(self):
        d = doc_with_elements(3)
        removed = doc_mod.remove_element(d, 1)
        assert removed is not None
        assert len(d["elements"]) == 2

    def test_remove_element_out_of_range_raises(self):
        d = fresh_doc()
        with pytest.raises(IndexError):
            doc_mod.remove_element(d, 0)

    def test_remove_element_reindexes(self):
        d = doc_with_elements(3)
        doc_mod.remove_element(d, 0)
        for i, e in enumerate(d["elements"]):
            assert e["index"] == i


# ════════════════════════════════════════════════════════════════
# Element Tests
# ════════════════════════════════════════════════════════════════

class TestElements:
    def test_add_rect_defaults(self):
        d = fresh_doc()
        r = elem_mod.add_rect(d)
        assert r["type"] == "rect"
        assert r["width"] == 100
        assert r["height"] == 100
        assert r["rx"] == 0
        assert r["index"] == 0

    def test_add_rect_custom(self):
        d = fresh_doc()
        r = elem_mod.add_rect(d, x=50, y=75, width=200, height=150, rx=10)
        assert r["x"] == 50
        assert r["y"] == 75
        assert r["rx"] == 10

    def test_add_rect_with_id(self):
        d = fresh_doc()
        r = elem_mod.add_rect(d, id="myRect")
        assert r["id"] == "myRect"

    def test_add_rect_auto_id(self):
        d = fresh_doc()
        r = elem_mod.add_rect(d)
        assert r["id"].startswith("rect")

    def test_add_rect_invalid_width_raises(self):
        d = fresh_doc()
        with pytest.raises(ValueError, match="must be positive"):
            elem_mod.add_rect(d, width=0, height=100)

    def test_add_rect_invalid_height_raises(self):
        d = fresh_doc()
        with pytest.raises(ValueError, match="must be positive"):
            elem_mod.add_rect(d, width=100, height=-5)

    def test_add_rect_negative_rx_raises(self):
        d = fresh_doc()
        with pytest.raises(ValueError, match="non-negative"):
            elem_mod.add_rect(d, rx=-1)

    def test_add_circle_defaults(self):
        d = fresh_doc()
        c = elem_mod.add_circle(d)
        assert c["type"] == "circle"
        assert c["r"] == 50
        assert c["cx"] == 0

    def test_add_circle_custom(self):
        d = fresh_doc()
        c = elem_mod.add_circle(d, cx=200, cy=300, r=75)
        assert c["cx"] == 200
        assert c["cy"] == 300
        assert c["r"] == 75

    def test_add_circle_invalid_radius_raises(self):
        d = fresh_doc()
        with pytest.raises(ValueError, match="must be positive"):
            elem_mod.add_circle(d, r=0)

    def test_add_circle_negative_radius_raises(self):
        d = fresh_doc()
        with pytest.raises(ValueError, match="must be positive"):
            elem_mod.add_circle(d, r=-5)

    def test_add_ellipse(self):
        d = fresh_doc()
        e = elem_mod.add_ellipse(d, cx=100, cy=100, rx=80, ry=40)
        assert e["type"] == "ellipse"
        assert e["rx"] == 80
        assert e["ry"] == 40

    def test_add_ellipse_invalid_rx_raises(self):
        d = fresh_doc()
        with pytest.raises(ValueError, match="must be positive"):
            elem_mod.add_ellipse(d, rx=0, ry=50)

    def test_add_ellipse_invalid_ry_raises(self):
        d = fresh_doc()
        with pytest.raises(ValueError, match="must be positive"):
            elem_mod.add_ellipse(d, rx=50, ry=-1)

    def test_add_line(self):
        d = fresh_doc()
        l = elem_mod.add_line(d, x1=0, y1=0, x2=200, y2=200)
        assert l["type"] == "line"
        assert l["x1"] == 0
        assert l["x2"] == 200

    def test_add_line_auto_id(self):
        d = fresh_doc()
        l = elem_mod.add_line(d)
        assert l["id"].startswith("line")

    def test_add_path(self):
        d = fresh_doc()
        p = elem_mod.add_path(d, d="M 0 0 L 100 100 Z")
        assert p["type"] == "path"
        assert "M 0 0" in p["d"]

    def test_add_path_empty_raises(self):
        d = fresh_doc()
        with pytest.raises(ValueError, match="cannot be empty"):
            elem_mod.add_path(d, d="")

    def test_add_text(self):
        d = fresh_doc()
        t = elem_mod.add_text(d, x=10, y=20, text="Hello", font_size=24)
        assert t["type"] == "text"
        assert t["text"] == "Hello"
        assert t["font_size"] == 24

    def test_add_text_empty_raises(self):
        d = fresh_doc()
        with pytest.raises(ValueError, match="cannot be empty"):
            elem_mod.add_text(d, text="")

    def test_add_text_invalid_font_size_raises(self):
        d = fresh_doc()
        with pytest.raises(ValueError, match="must be positive"):
            elem_mod.add_text(d, text="Hi", font_size=0)

    def test_add_polygon(self):
        d = fresh_doc()
        p = elem_mod.add_polygon(d, points="0,0 100,0 50,100")
        assert p["type"] == "polygon"
        assert "0,0" in p["points"]

    def test_add_polygon_empty_raises(self):
        d = fresh_doc()
        with pytest.raises(ValueError, match="cannot be empty"):
            elem_mod.add_polygon(d, points="")

    def test_element_index_sequential(self):
        d = fresh_doc()
        elem_mod.add_rect(d)
        elem_mod.add_circle(d)
        elem_mod.add_line(d)
        assert d["elements"][0]["index"] == 0
        assert d["elements"][1]["index"] == 1
        assert d["elements"][2]["index"] == 2

    def test_duplicate_element(self):
        d = fresh_doc()
        elem_mod.add_rect(d, x=10, y=20, width=50, height=30)
        dup = elem_mod.duplicate_element(d, 0)
        assert len(d["elements"]) == 2
        assert dup["x"] == 10
        assert "_copy" in dup["id"]

    def test_duplicate_element_is_deep_copy(self):
        d = fresh_doc()
        elem_mod.add_rect(d)
        dup = elem_mod.duplicate_element(d, 0)
        dup["x"] = 999
        assert d["elements"][0]["x"] != 999

    def test_duplicate_element_invalid_index_raises(self):
        d = fresh_doc()
        with pytest.raises(IndexError):
            elem_mod.duplicate_element(d, 5)

    def test_multiple_element_types(self):
        d = fresh_doc()
        elem_mod.add_rect(d)
        elem_mod.add_circle(d)
        elem_mod.add_ellipse(d)
        elem_mod.add_line(d)
        elem_mod.add_path(d, d="M 0 0")
        elem_mod.add_text(d, text="Hi")
        elem_mod.add_polygon(d, points="0,0 1,1 2,0")
        types = [e["type"] for e in d["elements"]]
        assert "rect" in types
        assert "circle" in types
        assert "polygon" in types


# ════════════════════════════════════════════════════════════════
# Transform Tests
# ════════════════════════════════════════════════════════════════

class TestTransform:
    def test_translate(self):
        d = doc_with_rect()
        result = transform_mod.translate(d, 0, dx=50, dy=30)
        assert "translate(50,30)" in result["transform"]

    def test_translate_accumulates(self):
        d = doc_with_rect()
        transform_mod.translate(d, 0, dx=10, dy=20)
        transform_mod.translate(d, 0, dx=5, dy=5)
        t = d["elements"][0]["transform"]
        assert "translate(10,20)" in t
        assert "translate(5,5)" in t

    def test_translate_invalid_index_raises(self):
        d = fresh_doc()
        with pytest.raises(IndexError):
            transform_mod.translate(d, 0, dx=10, dy=10)

    def test_scale_uniform(self):
        d = doc_with_rect()
        result = transform_mod.scale_element(d, 0, sx=2.0)
        assert "scale(2.0,2.0)" in result["transform"]

    def test_scale_non_uniform(self):
        d = doc_with_rect()
        result = transform_mod.scale_element(d, 0, sx=2.0, sy=0.5)
        assert "scale(2.0,0.5)" in result["transform"]

    def test_scale_zero_raises(self):
        d = doc_with_rect()
        with pytest.raises(ValueError, match="cannot be zero"):
            transform_mod.scale_element(d, 0, sx=0)

    def test_scale_negative_allowed(self):
        d = doc_with_rect()
        result = transform_mod.scale_element(d, 0, sx=-1, sy=1)
        assert "scale(-1,1)" in result["transform"]

    def test_rotate(self):
        d = doc_with_rect()
        result = transform_mod.rotate_element(d, 0, angle=45)
        assert "rotate(45)" in result["transform"]

    def test_rotate_with_center(self):
        d = doc_with_rect()
        result = transform_mod.rotate_element(d, 0, angle=90, cx=100, cy=100)
        assert "rotate(90,100,100)" in result["transform"]

    def test_rotate_invalid_index_raises(self):
        d = fresh_doc()
        with pytest.raises(IndexError):
            transform_mod.rotate_element(d, 0, angle=45)

    def test_reset_transform(self):
        d = doc_with_rect()
        transform_mod.translate(d, 0, dx=50, dy=50)
        result = transform_mod.reset_transform(d, 0)
        assert result["transform"] is None

    def test_reset_transform_invalid_index_raises(self):
        d = fresh_doc()
        with pytest.raises(IndexError):
            transform_mod.reset_transform(d, 0)

    def test_flip_horizontal(self):
        d = doc_with_rect()
        result = transform_mod.flip_horizontal(d, 0)
        assert "scale(-1,1)" in result["transform"]

    def test_flip_vertical(self):
        d = doc_with_rect()
        result = transform_mod.flip_vertical(d, 0)
        assert "scale(1,-1)" in result["transform"]

    def test_combined_transforms(self):
        d = doc_with_rect()
        transform_mod.translate(d, 0, dx=10, dy=20)
        transform_mod.rotate_element(d, 0, angle=30)
        transform_mod.scale_element(d, 0, sx=1.5)
        t = d["elements"][0]["transform"]
        assert "translate" in t
        assert "rotate" in t
        assert "scale" in t

    def test_skew_x(self):
        d = doc_with_rect()
        result = transform_mod.skew_x(d, 0, angle=15)
        assert "skewX(15)" in result["transform"]

    def test_skew_y(self):
        d = doc_with_rect()
        result = transform_mod.skew_y(d, 0, angle=20)
        assert "skewY(20)" in result["transform"]


# ════════════════════════════════════════════════════════════════
# Style Tests
# ════════════════════════════════════════════════════════════════

class TestStyle:
    def test_set_fill(self):
        d = doc_with_rect()
        result = style_mod.set_fill(d, 0, color="#ff0000")
        assert result["style"]["fill"] == "#ff0000"
        assert result["style"]["fill-opacity"] == 1.0

    def test_set_fill_with_opacity(self):
        d = doc_with_rect()
        style_mod.set_fill(d, 0, color="blue", opacity=0.5)
        assert d["elements"][0]["style"]["fill-opacity"] == 0.5

    def test_set_fill_invalid_opacity_high_raises(self):
        d = doc_with_rect()
        with pytest.raises(ValueError, match="0.0-1.0"):
            style_mod.set_fill(d, 0, color="red", opacity=1.5)

    def test_set_fill_invalid_opacity_low_raises(self):
        d = doc_with_rect()
        with pytest.raises(ValueError, match="0.0-1.0"):
            style_mod.set_fill(d, 0, color="red", opacity=-0.1)

    def test_set_stroke(self):
        d = doc_with_rect()
        result = style_mod.set_stroke(d, 0, color="#000000", width=2.0)
        assert result["style"]["stroke"] == "#000000"
        assert result["style"]["stroke-width"] == 2.0

    def test_set_stroke_invalid_width_raises(self):
        d = doc_with_rect()
        with pytest.raises(ValueError, match="non-negative"):
            style_mod.set_stroke(d, 0, color="black", width=-1)

    def test_set_stroke_invalid_opacity_raises(self):
        d = doc_with_rect()
        with pytest.raises(ValueError, match="0.0-1.0"):
            style_mod.set_stroke(d, 0, color="black", opacity=2.0)

    def test_set_opacity(self):
        d = doc_with_rect()
        result = style_mod.set_opacity(d, 0, opacity=0.7)
        assert result["style"]["opacity"] == 0.7

    def test_set_opacity_zero(self):
        d = doc_with_rect()
        result = style_mod.set_opacity(d, 0, opacity=0.0)
        assert result["style"]["opacity"] == 0.0

    def test_set_opacity_invalid_raises(self):
        d = doc_with_rect()
        with pytest.raises(ValueError, match="0.0-1.0"):
            style_mod.set_opacity(d, 0, opacity=1.1)

    def test_set_fill_none(self):
        d = doc_with_rect()
        result = style_mod.set_fill_none(d, 0)
        assert result["style"]["fill"] == "none"

    def test_set_stroke_dash(self):
        d = doc_with_rect()
        result = style_mod.set_stroke_dash(d, 0, dasharray="5,3")
        assert result["style"]["stroke-dasharray"] == "5,3"

    def test_set_stroke_linecap_butt(self):
        d = doc_with_rect()
        result = style_mod.set_stroke_linecap(d, 0, linecap="butt")
        assert result["style"]["stroke-linecap"] == "butt"

    def test_set_stroke_linecap_round(self):
        d = doc_with_rect()
        result = style_mod.set_stroke_linecap(d, 0, linecap="round")
        assert result["style"]["stroke-linecap"] == "round"

    def test_set_stroke_linecap_square(self):
        d = doc_with_rect()
        result = style_mod.set_stroke_linecap(d, 0, linecap="square")
        assert result["style"]["stroke-linecap"] == "square"

    def test_set_stroke_linecap_invalid_raises(self):
        d = doc_with_rect()
        with pytest.raises(ValueError, match="Unknown linecap"):
            style_mod.set_stroke_linecap(d, 0, linecap="triangle")

    def test_style_accumulates(self):
        d = doc_with_rect()
        style_mod.set_fill(d, 0, color="red")
        style_mod.set_stroke(d, 0, color="blue", width=3)
        style_mod.set_opacity(d, 0, opacity=0.9)
        s = d["elements"][0]["style"]
        assert "fill" in s
        assert "stroke" in s
        assert "opacity" in s

    def test_set_font_size(self):
        d = fresh_doc()
        elem_mod.add_text(d, text="Hi", font_size=16)
        result = style_mod.set_font_size(d, 0, size=32)
        assert result["style"]["font-size"] == 32

    def test_set_font_size_invalid_raises(self):
        d = fresh_doc()
        elem_mod.add_text(d, text="Hi")
        with pytest.raises(ValueError, match="must be positive"):
            style_mod.set_font_size(d, 0, size=0)

    def test_set_font_family(self):
        d = fresh_doc()
        elem_mod.add_text(d, text="Hi")
        result = style_mod.set_font_family(d, 0, family="monospace")
        assert result["style"]["font-family"] == "monospace"

    def test_style_invalid_index_raises(self):
        d = fresh_doc()
        with pytest.raises(IndexError):
            style_mod.set_fill(d, 0, color="red")

    def test_set_stroke_linejoin(self):
        d = doc_with_rect()
        result = style_mod.set_stroke_linejoin(d, 0, linejoin="round")
        assert result["style"]["stroke-linejoin"] == "round"

    def test_set_stroke_linejoin_invalid_raises(self):
        d = doc_with_rect()
        with pytest.raises(ValueError, match="Unknown linejoin"):
            style_mod.set_stroke_linejoin(d, 0, linejoin="bad")


# ════════════════════════════════════════════════════════════════
# Export Tests
# ════════════════════════════════════════════════════════════════

class TestExport:
    def test_generate_svg_basic(self):
        d = fresh_doc()
        svg = export_mod.generate_svg(d)
        assert svg.startswith("<svg")
        assert "</svg>" in svg
        assert 'xmlns="http://www.w3.org/2000/svg"' in svg

    def test_generate_svg_dimensions(self):
        d = doc_mod.create_document(width=1280, height=720)
        svg = export_mod.generate_svg(d)
        assert 'width="1280"' in svg
        assert 'height="720"' in svg

    def test_generate_svg_with_rect(self):
        d = fresh_doc()
        elem_mod.add_rect(d, x=10, y=20, width=100, height=50)
        svg = export_mod.generate_svg(d)
        assert "<rect" in svg
        assert 'x="10"' in svg

    def test_generate_svg_with_circle(self):
        d = fresh_doc()
        elem_mod.add_circle(d, cx=100, cy=200, r=50)
        svg = export_mod.generate_svg(d)
        assert "<circle" in svg
        assert 'r="50"' in svg

    def test_generate_svg_with_ellipse(self):
        d = fresh_doc()
        elem_mod.add_ellipse(d, cx=200, cy=200, rx=100, ry=50)
        svg = export_mod.generate_svg(d)
        assert "<ellipse" in svg
        assert 'rx="100"' in svg

    def test_generate_svg_with_line(self):
        d = fresh_doc()
        elem_mod.add_line(d, x1=0, y1=0, x2=300, y2=300)
        svg = export_mod.generate_svg(d)
        assert "<line" in svg
        assert 'x2="300"' in svg

    def test_generate_svg_with_path(self):
        d = fresh_doc()
        elem_mod.add_path(d, d="M 10 10 L 100 100 Z")
        svg = export_mod.generate_svg(d)
        assert "<path" in svg
        assert "M 10 10" in svg

    def test_generate_svg_with_text(self):
        d = fresh_doc()
        elem_mod.add_text(d, x=50, y=80, text="SVG Text")
        svg = export_mod.generate_svg(d)
        assert "<text" in svg
        assert "SVG Text" in svg

    def test_generate_svg_with_polygon(self):
        d = fresh_doc()
        elem_mod.add_polygon(d, points="0,0 100,0 50,100")
        svg = export_mod.generate_svg(d)
        assert "<polygon" in svg
        assert "0,0" in svg

    def test_generate_svg_with_style(self):
        d = fresh_doc()
        elem_mod.add_rect(d)
        style_mod.set_fill(d, 0, color="#ff0000")
        svg = export_mod.generate_svg(d)
        assert "ff0000" in svg
        assert 'style="' in svg

    def test_generate_svg_with_transform(self):
        d = fresh_doc()
        elem_mod.add_rect(d)
        transform_mod.translate(d, 0, dx=50, dy=50)
        svg = export_mod.generate_svg(d)
        assert 'transform="' in svg
        assert "translate" in svg

    def test_generate_svg_multiple_elements(self):
        d = fresh_doc()
        elem_mod.add_rect(d)
        elem_mod.add_circle(d)
        elem_mod.add_line(d)
        svg = export_mod.generate_svg(d)
        assert svg.count("<rect") == 1
        assert svg.count("<circle") == 1
        assert svg.count("<line") == 1

    def test_export_info_png(self):
        d = fresh_doc()
        info = export_mod.export_info(d, "/tmp/out.png", fmt="PNG")
        assert info["format"] == "PNG"
        assert info["output_path"] == "/tmp/out.png"
        assert "inkscape" in info["command"]

    def test_export_info_pdf(self):
        d = fresh_doc()
        info = export_mod.export_info(d, "/tmp/out.pdf", fmt="PDF")
        assert info["format"] == "PDF"

    def test_export_info_invalid_format_raises(self):
        d = fresh_doc()
        with pytest.raises(ValueError, match="Unknown format"):
            export_mod.export_info(d, "/tmp/out.bmp", fmt="BMP")

    def test_export_info_case_insensitive(self):
        d = fresh_doc()
        info = export_mod.export_info(d, "/tmp/out.svg", fmt="svg")
        assert info["format"] == "SVG"

    def test_export_info_element_count(self):
        d = fresh_doc()
        elem_mod.add_rect(d)
        elem_mod.add_circle(d)
        info = export_mod.export_info(d, "/tmp/out.png")
        assert info["element_count"] == 2

    def test_export_info_canvas_string(self):
        d = doc_mod.create_document(width=800, height=600, units="px")
        info = export_mod.export_info(d, "/tmp/out.png")
        assert "800" in info["canvas"]
        assert "600" in info["canvas"]

    def test_list_export_formats(self):
        fmts = export_mod.list_export_formats()
        assert "PNG" in fmts
        assert "PDF" in fmts
        assert "SVG" in fmts
        assert len(fmts) >= 4

    def test_generate_svg_empty_doc(self):
        d = fresh_doc()
        svg = export_mod.generate_svg(d)
        assert "<svg" in svg
        assert "</svg>" in svg
        # No child elements between tags
        import re
        inner = re.sub(r'<svg[^>]*>', '', svg).replace('</svg>', '').strip()
        assert inner == ""


# ════════════════════════════════════════════════════════════════
# Integration Tests
# ════════════════════════════════════════════════════════════════

class TestIntegration:
    def test_full_svg_workflow(self):
        """Create doc, add shapes, style, transform, export."""
        d = doc_mod.create_document(width=500, height=400, name="Logo")
        elem_mod.add_rect(d, x=10, y=10, width=100, height=50)
        elem_mod.add_circle(d, cx=300, cy=200, r=80)
        elem_mod.add_text(d, x=50, y=300, text="Logo")
        style_mod.set_fill(d, 0, color="#4488ff")
        style_mod.set_stroke(d, 0, color="#000000", width=2)
        style_mod.set_opacity(d, 1, opacity=0.8)
        transform_mod.translate(d, 0, dx=20, dy=10)
        transform_mod.rotate_element(d, 1, angle=15)
        svg = export_mod.generate_svg(d)
        assert "<rect" in svg
        assert "<circle" in svg
        assert "<text" in svg
        assert "4488ff" in svg

    def test_undo_remove_element(self):
        """Undo restores removed element."""
        state = InkscapeState()
        doc = fresh_doc()
        state.set_doc(doc)
        elem_mod.add_rect(state.doc)
        state.snapshot("before remove")
        doc_mod.remove_element(state.doc, 0)
        assert len(state.doc["elements"]) == 0
        state.undo()
        assert len(state.doc["elements"]) == 1

    def test_duplicate_then_style(self):
        d = fresh_doc()
        elem_mod.add_rect(d, x=0, y=0, width=100, height=100)
        dup = elem_mod.duplicate_element(d, 0)
        style_mod.set_fill(d, 1, color="#ff0000")
        # Original should not have red fill
        assert d["elements"][0]["style"].get("fill") != "#ff0000"
        # Dup should
        assert d["elements"][1]["style"]["fill"] == "#ff0000"

    def test_canvas_resize_updates_viewbox(self):
        d = fresh_doc()
        doc_mod.set_canvas(d, 1920, 1080)
        assert "1920" in d["viewBox"]
        assert "1080" in d["viewBox"]

    def test_svg_generation_includes_ids(self):
        d = fresh_doc()
        elem_mod.add_rect(d, id="header")
        svg = export_mod.generate_svg(d)
        assert 'id="header"' in svg
