"""Tests for GIMP MCP server tools — 120+ tests covering all modules."""
import json
import os
import pytest
import tempfile

from mcp_anything.gimp.state import GIMPState
from mcp_anything.gimp.core import image as image_mod
from mcp_anything.gimp.core import layers as layers_mod
from mcp_anything.gimp.core import filters as filters_mod
from mcp_anything.gimp.core import selection as selection_mod
from mcp_anything.gimp.core import text as text_mod
from mcp_anything.gimp.core import export as export_mod


# ═══════════════════════════════════════════════════════════════
#  Helpers
# ═══════════════════════════════════════════════════════════════

def make_image(width=800, height=600, mode="RGB", name="test"):
    return image_mod.create_image(width=width, height=height, mode=mode, name=name)


def make_image_with_layer(width=800, height=600):
    project = make_image(width=width, height=height)
    layers_mod.add_layer(project, name="Layer 0")
    return project


# ═══════════════════════════════════════════════════════════════
#  GIMPState tests (18 tests)
# ═══════════════════════════════════════════════════════════════

class TestGIMPState:
    def test_initial_has_no_project(self):
        state = GIMPState()
        assert not state.has_project()

    def test_set_project(self):
        state = GIMPState()
        project = make_image()
        state.set_project(project)
        assert state.has_project()
        assert state.project["name"] == "test"

    def test_status_no_project(self):
        state = GIMPState()
        status = state.status()
        assert not status["has_project"]
        assert status["undo_levels"] == 0
        assert status["redo_levels"] == 0

    def test_status_with_project(self):
        state = GIMPState()
        state.set_project(make_image())
        status = state.status()
        assert status["has_project"]
        assert not status["modified"]

    def test_snapshot_undo(self):
        state = GIMPState()
        project = make_image(name="original")
        state.set_project(project)
        state.snapshot("before rename")
        project["name"] = "renamed"
        state.undo()
        assert state.project["name"] == "original"

    def test_undo_empty_raises(self):
        state = GIMPState()
        with pytest.raises(RuntimeError, match="Nothing to undo"):
            state.undo()

    def test_undo_increments_redo(self):
        state = GIMPState()
        state.set_project(make_image())
        state.snapshot("step1")
        state.project["name"] = "changed"
        state.undo()
        assert state.status()["redo_levels"] == 1

    def test_redo(self):
        state = GIMPState()
        project = make_image(name="original")
        state.set_project(project)
        state.snapshot("before rename")
        project["name"] = "changed"
        state.undo()
        assert state.project["name"] == "original"
        state.redo()
        assert state.project["name"] == "changed"

    def test_redo_empty_raises(self):
        state = GIMPState()
        with pytest.raises(RuntimeError, match="Nothing to redo"):
            state.redo()

    def test_snapshot_clears_redo(self):
        state = GIMPState()
        state.set_project(make_image())
        state.snapshot("step1")
        state.project["name"] = "v1"
        state.undo()
        # New snapshot should clear redo
        state.snapshot("step2")
        assert state.status()["redo_levels"] == 0

    def test_undo_stack_limit(self):
        state = GIMPState()
        state.set_project(make_image())
        for i in range(60):
            state.snapshot(f"step{i}")
        assert state.status()["undo_levels"] <= 50

    def test_snapshot_marks_modified(self):
        state = GIMPState()
        state.set_project(make_image())
        assert not state.status()["modified"]
        state.snapshot("change")
        assert state.status()["modified"]

    def test_set_project_clears_modified(self):
        state = GIMPState()
        state.set_project(make_image())
        state.snapshot("change")
        state.set_project(make_image())
        assert not state.status()["modified"]

    def test_save_and_load(self, tmp_path):
        state = GIMPState()
        project = make_image(name="SaveTest")
        state.set_project(project)
        save_path = str(tmp_path / "test.gimp-mcp.json")
        state.save(save_path)
        assert os.path.exists(save_path)
        state2 = GIMPState()
        loaded = state2.load(save_path)
        assert loaded["name"] == "SaveTest"

    def test_save_no_path_raises(self):
        state = GIMPState()
        state.set_project(make_image())
        with pytest.raises(RuntimeError, match="No save path"):
            state.save()

    def test_save_with_path_argument(self, tmp_path):
        state = GIMPState()
        state.set_project(make_image(name="PathSave"))
        path = str(tmp_path / "pathsave.json")
        returned = state.save(path)
        assert returned == path
        assert state.status()["project_path"] == path

    def test_load_sets_path(self, tmp_path):
        state = GIMPState()
        state.set_project(make_image(name="Loaded"))
        path = str(tmp_path / "loaded.json")
        state.save(path)
        state2 = GIMPState()
        state2.load(path)
        assert state2.status()["project_path"] == path

    def test_undo_desc_returned(self):
        state = GIMPState()
        state.set_project(make_image())
        state.snapshot("important change")
        state.project["name"] = "changed"
        desc = state.undo()
        assert desc == "important change"


# ═══════════════════════════════════════════════════════════════
#  Image module tests (22 tests)
# ═══════════════════════════════════════════════════════════════

class TestImage:
    def test_create_basic(self):
        project = make_image()
        assert project["width"] == 800
        assert project["height"] == 600
        assert project["mode"] == "RGB"
        assert project["name"] == "test"

    def test_create_custom_size(self):
        project = make_image(width=1920, height=1080)
        assert project["width"] == 1920
        assert project["height"] == 1080

    def test_create_rgba_mode(self):
        project = make_image(mode="RGBA")
        assert project["mode"] == "RGBA"

    def test_create_grayscale_mode(self):
        project = make_image(mode="L")
        assert project["mode"] == "L"

    def test_create_invalid_width(self):
        with pytest.raises(ValueError, match="Invalid dimensions"):
            image_mod.create_image(width=0, height=600)

    def test_create_invalid_height(self):
        with pytest.raises(ValueError, match="Invalid dimensions"):
            image_mod.create_image(width=800, height=-1)

    def test_create_invalid_mode(self):
        with pytest.raises(ValueError, match="Unknown mode"):
            image_mod.create_image(mode="XYZ")

    def test_create_has_empty_layers(self):
        project = make_image()
        assert project["layers"] == []

    def test_create_has_dpi(self):
        project = make_image()
        assert project["dpi"] == 72

    def test_get_image_info(self):
        project = make_image(width=1024, height=768, mode="RGBA", name="InfoTest")
        info = image_mod.get_image_info(project)
        assert info["width"] == 1024
        assert info["height"] == 768
        assert info["mode"] == "RGBA"
        assert info["name"] == "InfoTest"
        assert info["layer_count"] == 0

    def test_get_image_info_with_layers(self):
        project = make_image_with_layer()
        info = image_mod.get_image_info(project)
        assert info["layer_count"] == 1

    def test_resize_image(self):
        project = make_image(width=800, height=600)
        result = image_mod.resize_image(project, 1920, 1080)
        assert project["width"] == 1920
        assert project["height"] == 1080
        assert result["resized_from"] == "800x600"
        assert result["resized_to"] == "1920x1080"

    def test_resize_invalid_width(self):
        project = make_image()
        with pytest.raises(ValueError):
            image_mod.resize_image(project, 0, 600)

    def test_resize_invalid_resample(self):
        project = make_image()
        with pytest.raises(ValueError, match="Unknown resample"):
            image_mod.resize_image(project, 800, 600, resample="MAGIC")

    def test_resize_returns_resample_method(self):
        project = make_image()
        result = image_mod.resize_image(project, 400, 300, resample="BICUBIC")
        assert result["resample"] == "BICUBIC"

    def test_crop_image(self):
        project = make_image(width=800, height=600)
        result = image_mod.crop_image(project, 100, 50, 400, 300)
        assert project["width"] == 400
        assert project["height"] == 300
        assert result["cropped_from"] == "800x600"
        assert result["origin"] == "100,50"

    def test_crop_negative_origin(self):
        project = make_image()
        with pytest.raises(ValueError, match="non-negative"):
            image_mod.crop_image(project, -1, 0, 400, 300)

    def test_crop_exceeds_bounds(self):
        project = make_image(width=800, height=600)
        with pytest.raises(ValueError, match="exceeds image bounds"):
            image_mod.crop_image(project, 500, 0, 400, 300)

    def test_rotate_image(self):
        project = make_image(width=800, height=600)
        result = image_mod.rotate_image(project, 45)
        assert result["rotated_by"] == 45

    def test_rotate_90_with_expand(self):
        project = make_image(width=800, height=600)
        image_mod.rotate_image(project, 90, expand=True)
        assert project["width"] == 600
        assert project["height"] == 800

    def test_flip_horizontal(self):
        project = make_image()
        result = image_mod.flip_image(project, "horizontal")
        assert result["flipped"] == "horizontal"

    def test_flip_vertical(self):
        project = make_image()
        result = image_mod.flip_image(project, "vertical")
        assert result["flipped"] == "vertical"

    def test_flip_invalid_axis(self):
        project = make_image()
        with pytest.raises(ValueError, match="axis must be"):
            image_mod.flip_image(project, "diagonal")

    def test_flatten_no_layers(self):
        project = make_image()
        result = image_mod.flatten_image(project)
        assert result["flattened"] == 0

    def test_flatten_with_layers(self):
        project = make_image()
        layers_mod.add_layer(project, "A")
        layers_mod.add_layer(project, "B")
        layers_mod.add_layer(project, "C")
        result = image_mod.flatten_image(project)
        assert result["flattened"] == 3
        assert result["merged_into"] == "Background"
        assert len(project["layers"]) == 1
        assert project["layers"][0]["name"] == "Background"

    def test_scale_canvas(self):
        project = make_image(width=800, height=600)
        result = image_mod.scale_canvas(project, 1200, 900)
        assert project["width"] == 1200
        assert project["height"] == 900
        assert result["from"] == "800x600"
        assert result["to"] == "1200x900"

    def test_scale_canvas_invalid_anchor(self):
        project = make_image()
        with pytest.raises(ValueError, match="Unknown anchor"):
            image_mod.scale_canvas(project, 1200, 900, anchor="nowhere")

    def test_scale_canvas_valid_anchors(self):
        for anchor in ["center", "top-left", "top-right", "bottom-left", "bottom-right", "top", "bottom", "left", "right"]:
            project = make_image()
            result = image_mod.scale_canvas(project, 1000, 800, anchor=anchor)
            assert result["anchor"] == anchor

    def test_set_dpi(self):
        project = make_image()
        result = image_mod.set_dpi(project, 300)
        assert project["dpi"] == 300
        assert result["from"] == 72
        assert result["to"] == 300

    def test_set_dpi_invalid(self):
        project = make_image()
        with pytest.raises(ValueError, match="DPI must be positive"):
            image_mod.set_dpi(project, 0)

    def test_create_all_modes(self):
        for mode in ["RGB", "RGBA", "L", "LA", "CMYK", "P"]:
            project = image_mod.create_image(mode=mode)
            assert project["mode"] == mode


# ═══════════════════════════════════════════════════════════════
#  Layers module tests (22 tests)
# ═══════════════════════════════════════════════════════════════

class TestLayers:
    def test_add_layer_basic(self):
        project = make_image()
        layer = layers_mod.add_layer(project, name="MyLayer")
        assert layer["name"] == "MyLayer"
        assert layer["index"] == 0
        assert layer["type"] == "raster"
        assert layer["opacity"] == 100
        assert layer["mode"] == "normal"
        assert layer["visible"] is True

    def test_add_layer_auto_name(self):
        project = make_image()
        layer = layers_mod.add_layer(project)
        assert layer["name"] == "Layer 0"

    def test_add_layer_increments_index(self):
        project = make_image()
        layers_mod.add_layer(project, "A")
        layers_mod.add_layer(project, "B")
        layer = layers_mod.add_layer(project, "C")
        assert layer["index"] == 2

    def test_add_layer_custom_size(self):
        project = make_image(width=800, height=600)
        layer = layers_mod.add_layer(project, width=200, height=200)
        assert layer["width"] == 200
        assert layer["height"] == 200

    def test_add_layer_defaults_to_image_size(self):
        project = make_image(width=800, height=600)
        layer = layers_mod.add_layer(project)
        assert layer["width"] == 800
        assert layer["height"] == 600

    def test_add_layer_with_opacity(self):
        project = make_image()
        layer = layers_mod.add_layer(project, opacity=50)
        assert layer["opacity"] == 50

    def test_add_layer_with_mode(self):
        project = make_image()
        layer = layers_mod.add_layer(project, mode="multiply")
        assert layer["mode"] == "multiply"

    def test_add_layer_invalid_mode(self):
        project = make_image()
        with pytest.raises(ValueError, match="Unknown blend mode"):
            layers_mod.add_layer(project, mode="invalid_mode")

    def test_add_layer_invalid_opacity_low(self):
        project = make_image()
        with pytest.raises(ValueError, match="Opacity must be 0-100"):
            layers_mod.add_layer(project, opacity=-1)

    def test_add_layer_invalid_opacity_high(self):
        project = make_image()
        with pytest.raises(ValueError, match="Opacity must be 0-100"):
            layers_mod.add_layer(project, opacity=101)

    def test_remove_layer(self):
        project = make_image()
        layers_mod.add_layer(project, "A")
        layers_mod.add_layer(project, "B")
        removed = layers_mod.remove_layer(project, 0)
        assert removed["name"] == "A"
        assert len(project["layers"]) == 1
        assert project["layers"][0]["index"] == 0

    def test_remove_layer_out_of_range(self):
        project = make_image()
        with pytest.raises(IndexError):
            layers_mod.remove_layer(project, 5)

    def test_get_layer(self):
        project = make_image()
        layers_mod.add_layer(project, "First")
        layer = layers_mod.get_layer(project, 0)
        assert layer["name"] == "First"

    def test_get_layer_out_of_range(self):
        project = make_image()
        with pytest.raises(IndexError):
            layers_mod.get_layer(project, 0)

    def test_list_layers_empty(self):
        project = make_image()
        assert layers_mod.list_layers(project) == []

    def test_list_layers(self):
        project = make_image()
        layers_mod.add_layer(project, "A")
        layers_mod.add_layer(project, "B")
        listed = layers_mod.list_layers(project)
        assert len(listed) == 2

    def test_set_layer_opacity(self):
        project = make_image()
        layers_mod.add_layer(project)
        layers_mod.set_layer_opacity(project, 0, 75)
        assert project["layers"][0]["opacity"] == 75

    def test_set_layer_opacity_invalid(self):
        project = make_image()
        layers_mod.add_layer(project)
        with pytest.raises(ValueError):
            layers_mod.set_layer_opacity(project, 0, 150)

    def test_set_layer_mode(self):
        project = make_image()
        layers_mod.add_layer(project)
        layers_mod.set_layer_mode(project, 0, "screen")
        assert project["layers"][0]["mode"] == "screen"

    def test_set_layer_mode_invalid(self):
        project = make_image()
        layers_mod.add_layer(project)
        with pytest.raises(ValueError):
            layers_mod.set_layer_mode(project, 0, "glitter")

    def test_set_layer_visibility(self):
        project = make_image()
        layers_mod.add_layer(project)
        layers_mod.set_layer_visibility(project, 0, False)
        assert project["layers"][0]["visible"] is False

    def test_set_layer_visibility_true(self):
        project = make_image()
        layers_mod.add_layer(project)
        layers_mod.set_layer_visibility(project, 0, False)
        layers_mod.set_layer_visibility(project, 0, True)
        assert project["layers"][0]["visible"] is True

    def test_duplicate_layer(self):
        project = make_image()
        layers_mod.add_layer(project, "Original")
        dup = layers_mod.duplicate_layer(project, 0)
        assert dup["name"] == "Original copy"
        assert len(project["layers"]) == 2
        assert dup["index"] == 1

    def test_duplicate_layer_deep_copy(self):
        project = make_image()
        layers_mod.add_layer(project, "Original")
        dup = layers_mod.duplicate_layer(project, 0)
        dup["name"] = "Modified"
        assert project["layers"][0]["name"] == "Original"

    def test_merge_visible(self):
        project = make_image()
        layers_mod.add_layer(project, "A")
        layers_mod.add_layer(project, "B")
        layers_mod.add_layer(project, "Hidden")
        layers_mod.set_layer_visibility(project, 2, False)
        result = layers_mod.merge_visible(project)
        assert result["merged"] == 2
        visible_names = [l["name"] for l in project["layers"] if l["visible"]]
        assert "Merged" in visible_names

    def test_merge_visible_keeps_hidden(self):
        project = make_image()
        layers_mod.add_layer(project, "Visible")
        layers_mod.add_layer(project, "Hidden")
        layers_mod.set_layer_visibility(project, 1, False)
        layers_mod.merge_visible(project)
        hidden = [l for l in project["layers"] if not l["visible"]]
        assert len(hidden) == 1
        assert hidden[0]["name"] == "Hidden"

    def test_reorder_layer(self):
        project = make_image()
        layers_mod.add_layer(project, "A")
        layers_mod.add_layer(project, "B")
        layers_mod.add_layer(project, "C")
        layers = layers_mod.reorder_layer(project, 0, 2)
        assert layers[0]["name"] == "B"
        assert layers[1]["name"] == "C"
        assert layers[2]["name"] == "A"

    def test_reorder_layer_out_of_range(self):
        project = make_image()
        layers_mod.add_layer(project, "A")
        with pytest.raises(IndexError):
            layers_mod.reorder_layer(project, 0, 5)

    def test_reorder_layer_reindexes(self):
        project = make_image()
        layers_mod.add_layer(project, "A")
        layers_mod.add_layer(project, "B")
        layers = layers_mod.reorder_layer(project, 1, 0)
        for i, layer in enumerate(layers):
            assert layer["index"] == i

    def test_lock_layer(self):
        project = make_image()
        layers_mod.add_layer(project)
        result = layers_mod.lock_layer(project, 0, True)
        assert result["locked"] is True

    def test_unlock_layer(self):
        project = make_image()
        layers_mod.add_layer(project)
        layers_mod.lock_layer(project, 0, True)
        result = layers_mod.lock_layer(project, 0, False)
        assert result["locked"] is False

    def test_all_blend_modes(self):
        for mode in layers_mod.BLEND_MODES:
            project = make_image()
            layer = layers_mod.add_layer(project, mode=mode)
            assert layer["mode"] == mode


# ═══════════════════════════════════════════════════════════════
#  Filters module tests (21 tests)
# ═══════════════════════════════════════════════════════════════

class TestFilters:
    def test_apply_filter_gaussian_blur(self):
        project = make_image_with_layer()
        result = filters_mod.apply_filter(project, 0, "gaussian_blur")
        assert result["applied"] == "gaussian_blur"
        assert result["layer"] == "Layer 0"

    def test_apply_filter_unknown_raises(self):
        project = make_image_with_layer()
        with pytest.raises(ValueError, match="Unknown filter"):
            filters_mod.apply_filter(project, 0, "magic_filter")

    def test_apply_filter_stores_in_layer(self):
        project = make_image_with_layer()
        filters_mod.apply_filter(project, 0, "invert")
        assert len(project["layers"][0]["filters"]) == 1
        assert project["layers"][0]["filters"][0]["filter"] == "invert"

    def test_apply_filter_with_params(self):
        project = make_image_with_layer()
        result = filters_mod.apply_filter(project, 0, "gaussian_blur", radius=5.0)
        assert result["params"]["radius"] == 5.0

    def test_apply_multiple_filters(self):
        project = make_image_with_layer()
        filters_mod.apply_filter(project, 0, "invert")
        filters_mod.apply_filter(project, 0, "gaussian_blur")
        assert len(project["layers"][0]["filters"]) == 2

    def test_remove_filter(self):
        project = make_image_with_layer()
        filters_mod.apply_filter(project, 0, "invert")
        result = filters_mod.remove_filter(project, 0, 0)
        assert result["removed"] == "invert"
        assert len(project["layers"][0]["filters"]) == 0

    def test_remove_filter_out_of_range(self):
        project = make_image_with_layer()
        with pytest.raises(IndexError):
            filters_mod.remove_filter(project, 0, 5)

    def test_list_filters(self):
        available = filters_mod.list_filters()
        assert "gaussian_blur" in available
        assert "invert" in available
        assert "brightness_contrast" in available
        assert "hue_saturation" in available
        assert isinstance(available, list)

    def test_list_all_expected_filters(self):
        available = filters_mod.list_filters()
        expected = [
            "gaussian_blur", "motion_blur", "sharpen", "unsharp_mask",
            "brightness_contrast", "hue_saturation", "curves", "levels",
            "color_balance", "invert", "desaturate", "posterize", "threshold",
            "edge_detect", "emboss", "noise_reduction", "add_noise",
            "pixelize", "vignette",
        ]
        for f in expected:
            assert f in available, f"Missing filter: {f}"

    def test_list_layer_filters_empty(self):
        project = make_image_with_layer()
        filters = filters_mod.list_layer_filters(project, 0)
        assert filters == []

    def test_list_layer_filters_with_applied(self):
        project = make_image_with_layer()
        filters_mod.apply_filter(project, 0, "invert")
        filters_mod.apply_filter(project, 0, "gaussian_blur")
        filters = filters_mod.list_layer_filters(project, 0)
        assert len(filters) == 2

    def test_brightness_contrast(self):
        project = make_image_with_layer()
        result = filters_mod.adjust_brightness_contrast(project, 0, brightness=20, contrast=10)
        assert result["applied"] == "brightness_contrast"
        assert result["params"]["brightness"] == 20
        assert result["params"]["contrast"] == 10

    def test_brightness_out_of_range(self):
        project = make_image_with_layer()
        with pytest.raises(ValueError, match="Brightness must be"):
            filters_mod.adjust_brightness_contrast(project, 0, brightness=200)

    def test_contrast_out_of_range(self):
        project = make_image_with_layer()
        with pytest.raises(ValueError, match="Contrast must be"):
            filters_mod.adjust_brightness_contrast(project, 0, contrast=-200)

    def test_hue_saturation(self):
        project = make_image_with_layer()
        result = filters_mod.adjust_hue_saturation(project, 0, hue=30, saturation=50, lightness=-10)
        assert result["applied"] == "hue_saturation"
        assert result["params"]["hue"] == 30

    def test_hue_out_of_range(self):
        project = make_image_with_layer()
        with pytest.raises(ValueError, match="Hue must be"):
            filters_mod.adjust_hue_saturation(project, 0, hue=200)

    def test_blur(self):
        project = make_image_with_layer()
        result = filters_mod.blur(project, 0, radius=3.0)
        assert result["applied"] == "gaussian_blur"
        assert result["params"]["radius"] == 3.0

    def test_blur_invalid_radius(self):
        project = make_image_with_layer()
        with pytest.raises(ValueError, match="Radius must be positive"):
            filters_mod.blur(project, 0, radius=0)

    def test_sharpen(self):
        project = make_image_with_layer()
        result = filters_mod.sharpen(project, 0, amount=75)
        assert result["applied"] == "sharpen"
        assert result["params"]["amount"] == 75

    def test_sharpen_invalid_amount(self):
        project = make_image_with_layer()
        with pytest.raises(ValueError, match="Amount must be 0-100"):
            filters_mod.sharpen(project, 0, amount=150)

    def test_filter_on_invalid_layer_index(self):
        project = make_image()  # no layers
        with pytest.raises(IndexError):
            filters_mod.apply_filter(project, 0, "invert")


# ═══════════════════════════════════════════════════════════════
#  Selection module tests (18 tests)
# ═══════════════════════════════════════════════════════════════

class TestSelection:
    def test_select_rectangle(self):
        project = make_image(width=800, height=600)
        sel = selection_mod.select_rectangle(project, 100, 50, 300, 200)
        assert sel["type"] == "rectangle"
        assert sel["x"] == 100
        assert sel["y"] == 50
        assert sel["width"] == 300
        assert sel["height"] == 200

    def test_select_rectangle_stores_in_project(self):
        project = make_image(width=800, height=600)
        selection_mod.select_rectangle(project, 0, 0, 400, 300)
        assert len(project["selections"]) == 1

    def test_select_rectangle_negative_origin(self):
        project = make_image()
        with pytest.raises(ValueError, match="non-negative"):
            selection_mod.select_rectangle(project, -10, 0, 100, 100)

    def test_select_rectangle_exceeds_bounds(self):
        project = make_image(width=800, height=600)
        with pytest.raises(ValueError, match="exceeds image bounds"):
            selection_mod.select_rectangle(project, 700, 0, 200, 100)

    def test_select_rectangle_with_feather(self):
        project = make_image(width=800, height=600)
        sel = selection_mod.select_rectangle(project, 0, 0, 400, 300, feather=5.0)
        assert sel["feather"] == 5.0

    def test_select_rectangle_invalid_mode(self):
        project = make_image(width=800, height=600)
        with pytest.raises(ValueError, match="Unknown mode"):
            selection_mod.select_rectangle(project, 0, 0, 400, 300, mode="invalid")

    def test_select_ellipse(self):
        project = make_image(width=800, height=600)
        sel = selection_mod.select_ellipse(project, 100, 50, 300, 200)
        assert sel["type"] == "ellipse"

    def test_select_ellipse_bounds(self):
        project = make_image(width=800, height=600)
        with pytest.raises(ValueError, match="exceeds image bounds"):
            selection_mod.select_ellipse(project, 700, 0, 200, 100)

    def test_select_all(self):
        project = make_image(width=800, height=600)
        sel = selection_mod.select_all(project)
        assert sel["type"] == "all"
        assert sel["width"] == 800
        assert sel["height"] == 600
        assert sel["x"] == 0
        assert sel["y"] == 0

    def test_select_none(self):
        project = make_image(width=800, height=600)
        selection_mod.select_all(project)
        result = selection_mod.select_none(project)
        assert result["selected"] is False
        assert project["selections"] == []

    def test_invert_selection_with_existing(self):
        project = make_image(width=800, height=600)
        selection_mod.select_rectangle(project, 0, 0, 400, 300)
        result = selection_mod.invert_selection(project)
        assert result["inverted"] is True
        assert result["original_count"] == 1

    def test_invert_selection_empty_becomes_all(self):
        project = make_image(width=800, height=600)
        result = selection_mod.invert_selection(project)
        assert result["type"] == "all"

    def test_grow_selection(self):
        project = make_image(width=800, height=600)
        selection_mod.select_rectangle(project, 100, 100, 200, 200)
        result = selection_mod.grow_selection(project, 10)
        assert result["grown_by"] == 10

    def test_grow_selection_invalid(self):
        project = make_image(width=800, height=600)
        selection_mod.select_all(project)
        with pytest.raises(ValueError, match="Pixels must be positive"):
            selection_mod.grow_selection(project, 0)

    def test_grow_selection_no_selection(self):
        project = make_image(width=800, height=600)
        with pytest.raises(RuntimeError, match="No active selection"):
            selection_mod.grow_selection(project, 10)

    def test_shrink_selection(self):
        project = make_image(width=800, height=600)
        selection_mod.select_all(project)
        result = selection_mod.shrink_selection(project, 10)
        assert result["shrunk_by"] == 10

    def test_shrink_selection_no_selection(self):
        project = make_image(width=800, height=600)
        with pytest.raises(RuntimeError, match="No active selection"):
            selection_mod.shrink_selection(project, 10)

    def test_feather_selection(self):
        project = make_image(width=800, height=600)
        selection_mod.select_all(project)
        result = selection_mod.feather_selection(project, 10.0)
        assert result["feathered"] == 10.0
        assert project["selections"][0]["feather"] == 10.0

    def test_feather_selection_no_selection(self):
        project = make_image(width=800, height=600)
        with pytest.raises(RuntimeError, match="No active selection"):
            selection_mod.feather_selection(project, 5.0)

    def test_feather_selection_negative(self):
        project = make_image(width=800, height=600)
        selection_mod.select_all(project)
        with pytest.raises(ValueError, match="non-negative"):
            selection_mod.feather_selection(project, -1.0)

    def test_select_zero_width(self):
        project = make_image(width=800, height=600)
        with pytest.raises(ValueError, match="dimensions must be positive"):
            selection_mod.select_rectangle(project, 0, 0, 0, 100)

    def test_selection_modes(self):
        for mode in ["replace", "add", "subtract", "intersect"]:
            project = make_image(width=800, height=600)
            sel = selection_mod.select_rectangle(project, 0, 0, 400, 300, mode=mode)
            assert sel["mode"] == mode


# ═══════════════════════════════════════════════════════════════
#  Text module tests (14 tests)
# ═══════════════════════════════════════════════════════════════

class TestText:
    def test_add_text_layer(self):
        project = make_image()
        layer = text_mod.add_text_layer(project, "Hello World")
        assert layer["type"] == "text"
        assert layer["text"] == "Hello World"
        assert layer["font"] == "Sans"
        assert layer["size"] == 24
        assert layer["color"] == "#000000"

    def test_add_text_layer_custom_params(self):
        project = make_image()
        layer = text_mod.add_text_layer(
            project, "Custom", x=50, y=100,
            font="Arial", size=48, color="#ff0000"
        )
        assert layer["x"] == 50
        assert layer["y"] == 100
        assert layer["font"] == "Arial"
        assert layer["size"] == 48
        assert layer["color"] == "#ff0000"

    def test_add_text_layer_empty_text_raises(self):
        project = make_image()
        with pytest.raises(ValueError, match="Text cannot be empty"):
            text_mod.add_text_layer(project, "")

    def test_add_text_layer_invalid_size(self):
        project = make_image()
        with pytest.raises(ValueError, match="Font size must be positive"):
            text_mod.add_text_layer(project, "Hello", size=0)

    def test_add_text_layer_auto_name(self):
        project = make_image()
        layer = text_mod.add_text_layer(project, "Hello World")
        assert "Hello World" in layer["name"]

    def test_add_text_layer_custom_name(self):
        project = make_image()
        layer = text_mod.add_text_layer(project, "Hello", name="MyText")
        assert layer["name"] == "MyText"

    def test_add_text_appended_to_layers(self):
        project = make_image()
        layers_mod.add_layer(project, "Raster")
        text_mod.add_text_layer(project, "Hello")
        assert len(project["layers"]) == 2
        assert project["layers"][1]["type"] == "text"

    def test_set_text_content(self):
        project = make_image()
        text_mod.add_text_layer(project, "Original")
        layer = text_mod.set_text_content(project, 0, "Updated")
        assert layer["text"] == "Updated"

    def test_set_text_content_on_raster_raises(self):
        project = make_image()
        layers_mod.add_layer(project, "Raster")
        with pytest.raises(ValueError, match="not a text layer"):
            text_mod.set_text_content(project, 0, "Hello")

    def test_set_text_font(self):
        project = make_image()
        text_mod.add_text_layer(project, "Hello")
        layer = text_mod.set_text_font(project, 0, "Helvetica")
        assert layer["font"] == "Helvetica"

    def test_set_text_font_with_size(self):
        project = make_image()
        text_mod.add_text_layer(project, "Hello")
        layer = text_mod.set_text_font(project, 0, "Helvetica", size=36)
        assert layer["font"] == "Helvetica"
        assert layer["size"] == 36

    def test_set_text_font_invalid_size(self):
        project = make_image()
        text_mod.add_text_layer(project, "Hello")
        with pytest.raises(ValueError, match="Font size must be positive"):
            text_mod.set_text_font(project, 0, "Arial", size=-5)

    def test_set_text_font_on_raster_raises(self):
        project = make_image()
        layers_mod.add_layer(project, "Raster")
        with pytest.raises(ValueError, match="not a text layer"):
            text_mod.set_text_font(project, 0, "Arial")

    def test_set_text_color(self):
        project = make_image()
        text_mod.add_text_layer(project, "Hello")
        layer = text_mod.set_text_color(project, 0, "#ff5500")
        assert layer["color"] == "#ff5500"

    def test_set_text_color_on_raster_raises(self):
        project = make_image()
        layers_mod.add_layer(project, "Raster")
        with pytest.raises(ValueError, match="not a text layer"):
            text_mod.set_text_color(project, 0, "#ff0000")

    def test_text_layer_has_filters_field(self):
        project = make_image()
        layer = text_mod.add_text_layer(project, "Hello")
        assert "filters" in layer
        assert layer["filters"] == []

    def test_text_approximate_width(self):
        project = make_image()
        layer = text_mod.add_text_layer(project, "Hi", size=24)
        assert layer["width"] > 0


# ═══════════════════════════════════════════════════════════════
#  Export module tests (12 tests)
# ═══════════════════════════════════════════════════════════════

class TestExport:
    def test_list_formats(self):
        formats = export_mod.list_formats()
        assert "PNG" in formats
        assert "JPEG" in formats
        assert "WEBP" in formats
        assert "BMP" in formats
        assert "TIFF" in formats
        assert "GIF" in formats

    def test_generate_gimp_script(self):
        project = make_image(width=800, height=600)
        script = export_mod.generate_gimp_script(project, "/tmp/output.png", "PNG")
        assert "(let*" in script
        assert "gimp-image-new" in script
        assert "800" in script
        assert "600" in script

    def test_generate_script_png(self):
        project = make_image()
        script = export_mod.generate_gimp_script(project, "/tmp/out.png", "PNG")
        assert "file-png-save" in script
        assert "/tmp/out.png" in script

    def test_generate_script_jpeg(self):
        project = make_image()
        script = export_mod.generate_gimp_script(project, "/tmp/out.jpg", "JPEG")
        assert "file-jpeg-save" in script

    def test_generate_script_with_layers(self):
        project = make_image()
        layers_mod.add_layer(project, "BG")
        layers_mod.add_layer(project, "FG")
        script = export_mod.generate_gimp_script(project, "/tmp/out.png", "PNG")
        assert "layer0" in script
        assert "layer1" in script
        assert "BG" in script
        assert "FG" in script

    def test_generate_script_invalid_format(self):
        project = make_image()
        with pytest.raises(ValueError, match="Unknown format"):
            export_mod.generate_gimp_script(project, "/tmp/out.xyz", "XYZ")

    def test_export_info(self):
        project = make_image(width=800, height=600)
        info = export_mod.export_info(project, "/tmp/output.png", "PNG")
        assert info["output_path"] == "/tmp/output.png"
        assert info["format"] == "PNG"
        assert info["image_size"] == "800x600"
        assert info["layer_count"] == 0
        assert "command" in info
        assert "gimp" in info["command"]

    def test_export_info_jpeg(self):
        project = make_image()
        info = export_mod.export_info(project, "/tmp/output.jpg", "JPEG")
        assert info["format"] == "JPEG"

    def test_export_info_invalid_format(self):
        project = make_image()
        with pytest.raises(ValueError, match="Unknown format"):
            export_mod.export_info(project, "/tmp/out.xyz", "XYZ")

    def test_export_info_script_path(self):
        project = make_image()
        info = export_mod.export_info(project, "/tmp/output.png", "PNG")
        assert info["script_path"].endswith("_script.scm")

    def test_export_info_script_preview(self):
        project = make_image()
        info = export_mod.export_info(project, "/tmp/output.png", "PNG")
        assert "script_preview" in info
        assert len(info["script_preview"]) > 0

    def test_export_case_insensitive(self):
        project = make_image()
        # Should work with lowercase too
        info = export_mod.export_info(project, "/tmp/out.png", "png")
        assert info["format"] == "PNG"

    def test_export_layer_count(self):
        project = make_image()
        layers_mod.add_layer(project, "A")
        layers_mod.add_layer(project, "B")
        info = export_mod.export_info(project, "/tmp/out.png", "PNG")
        assert info["layer_count"] == 2


# ═══════════════════════════════════════════════════════════════
#  Integration / cross-module tests (10 tests)
# ═══════════════════════════════════════════════════════════════

class TestIntegration:
    def test_full_workflow(self):
        """Create image, add layers, apply filters, export."""
        project = make_image(width=1920, height=1080, mode="RGB", name="Workflow")
        # Add layers
        layers_mod.add_layer(project, "Background")
        layers_mod.add_layer(project, "Overlay", opacity=75, mode="multiply")
        # Add text
        text_mod.add_text_layer(project, "Title", x=100, y=100, size=72, color="#ffffff")
        # Apply filters
        filters_mod.blur(project, 0, radius=1.0)
        filters_mod.adjust_brightness_contrast(project, 1, brightness=20, contrast=10)
        # Make selection
        selection_mod.select_rectangle(project, 0, 0, 960, 540)
        # Check state
        info = image_mod.get_image_info(project)
        assert info["layer_count"] == 3
        assert len(project["selections"]) == 1
        # Export
        export_info = export_mod.export_info(project, "/tmp/workflow.png")
        assert export_info["layer_count"] == 3

    def test_undo_after_layer_operations(self):
        """State snapshot/undo on layer add."""
        state = GIMPState()
        project = make_image()
        state.set_project(project)
        state.snapshot("before add")
        layers_mod.add_layer(project, "NewLayer")
        assert len(project["layers"]) == 1
        state.undo()
        assert len(state.project["layers"]) == 0

    def test_layer_filter_pipeline(self):
        """Apply multiple filters then remove one."""
        project = make_image_with_layer()
        filters_mod.blur(project, 0, radius=2.0)
        filters_mod.sharpen(project, 0, amount=30)
        filters_mod.adjust_brightness_contrast(project, 0, brightness=10, contrast=5)
        assert len(project["layers"][0]["filters"]) == 3
        filters_mod.remove_filter(project, 0, 1)  # remove sharpen
        assert len(project["layers"][0]["filters"]) == 2
        assert project["layers"][0]["filters"][0]["filter"] == "gaussian_blur"
        assert project["layers"][0]["filters"][1]["filter"] == "brightness_contrast"

    def test_text_then_filter(self):
        """Add text layer, then apply filter to it."""
        project = make_image()
        text_mod.add_text_layer(project, "Hello")
        result = filters_mod.apply_filter(project, 0, "gaussian_blur", radius=1.0)
        assert result["applied"] == "gaussian_blur"

    def test_selection_then_clear(self):
        """Make selection then clear it."""
        project = make_image(width=800, height=600)
        selection_mod.select_rectangle(project, 100, 100, 200, 200)
        assert len(project["selections"]) == 1
        selection_mod.select_none(project)
        assert len(project["selections"]) == 0

    def test_crop_adjusts_layer_positions(self):
        """Crop image verifies layer x,y offsets adjusted."""
        project = make_image(width=800, height=600)
        layers_mod.add_layer(project, "MyLayer", x=200, y=100)
        image_mod.crop_image(project, 100, 50, 600, 400)
        assert project["layers"][0]["x"] == 100   # 200 - 100
        assert project["layers"][0]["y"] == 50    # 100 - 50

    def test_duplicate_then_modify_original(self):
        """Duplicated layer is truly independent."""
        project = make_image()
        layers_mod.add_layer(project, "Original")
        layers_mod.duplicate_layer(project, 0)
        project["layers"][0]["name"] = "Modified Original"
        assert project["layers"][1]["name"] == "Original copy"

    def test_flatten_resets_to_single_layer(self):
        """After flatten, only one layer exists."""
        project = make_image()
        for i in range(5):
            layers_mod.add_layer(project, f"Layer{i}")
        image_mod.flatten_image(project)
        assert len(project["layers"]) == 1

    def test_save_load_preserves_layers(self, tmp_path):
        """Save/load roundtrip preserves layer data."""
        state = GIMPState()
        project = make_image(name="Persist")
        state.set_project(project)
        layers_mod.add_layer(project, "MyLayer", opacity=75, mode="screen")
        text_mod.add_text_layer(project, "Hello")
        path = str(tmp_path / "persist.gimp-mcp.json")
        state.save(path)
        state2 = GIMPState()
        loaded = state2.load(path)
        assert loaded["name"] == "Persist"
        assert len(loaded["layers"]) == 2
        assert loaded["layers"][0]["name"] == "MyLayer"
        assert loaded["layers"][0]["opacity"] == 75

    def test_image_all_modes_with_layers(self):
        """All image modes accept layers."""
        for mode in ["RGB", "RGBA", "L"]:
            project = image_mod.create_image(width=100, height=100, mode=mode)
            layer = layers_mod.add_layer(project, "Layer")
            assert layer["width"] == 100
            assert layer["height"] == 100
