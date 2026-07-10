"""Tests for OBS Studio MCP server tools — 80+ tests."""
import pytest
from mcp_anything.obs.state import OBSState
from mcp_anything.obs.core import scenes as scenes_mod
from mcp_anything.obs.core import sources as sources_mod
from mcp_anything.obs.core import recording as recording_mod
from mcp_anything.obs.core import streaming as streaming_mod
from mcp_anything.obs.core import filters as filters_mod


# ────────────────────────────────────────────────────────────────
# Helpers
# ────────────────────────────────────────────────────────────────

def fresh_state() -> dict:
    return {"scenes": [], "active_scene": None, "recording": {}, "streaming": {}}


def state_with_scene(name: str = "Main") -> dict:
    s = fresh_state()
    scenes_mod.create_scene(s, name)
    return s


def state_with_source(scene: str = "Main", src_name: str = "Screen",
                       src_type: str = "display_capture") -> dict:
    s = state_with_scene(scene)
    sources_mod.add_source(s, scene, src_type, src_name)
    return s


# ════════════════════════════════════════════════════════════════
# OBSState Tests
# ════════════════════════════════════════════════════════════════

class TestOBSState:
    def test_initial_status(self):
        state = OBSState()
        status = state.status()
        assert status["has_session"] is False
        assert status["undo_levels"] == 0
        assert status["redo_levels"] == 0

    def test_set_session(self):
        state = OBSState()
        state.set_session({"scenes": []})
        assert state.has_session() is True

    def test_snapshot_undo(self):
        state = OBSState()
        data = {"value": 1}
        state.set_session(data)
        state.snapshot("before change")
        state.session["value"] = 2
        state.undo()
        assert state.session["value"] == 1

    def test_undo_empty_raises(self):
        state = OBSState()
        with pytest.raises(RuntimeError, match="Nothing to undo"):
            state.undo()

    def test_redo_empty_raises(self):
        state = OBSState()
        with pytest.raises(RuntimeError, match="Nothing to redo"):
            state.redo()

    def test_redo_after_undo(self):
        state = OBSState()
        data = {"value": 1}
        state.set_session(data)
        state.snapshot("before")
        state.session["value"] = 2
        state.undo()
        assert state.session["value"] == 1
        state.redo()
        assert state.session["value"] == 2

    def test_snapshot_clears_redo(self):
        state = OBSState()
        data = {"value": 1}
        state.set_session(data)
        state.snapshot("s1")
        state.session["value"] = 2
        state.undo()
        # New snapshot should clear redo
        state.snapshot("s2")
        with pytest.raises(RuntimeError, match="Nothing to redo"):
            state.redo()

    def test_multiple_undos(self):
        state = OBSState()
        state.set_session({"v": 0})
        state.snapshot("a"); state.session["v"] = 1
        state.snapshot("b"); state.session["v"] = 2
        state.undo()
        assert state.session["v"] == 1
        state.undo()
        assert state.session["v"] == 0

    def test_status_undo_levels(self):
        state = OBSState()
        state.set_session({})
        state.snapshot("x")
        assert state.status()["undo_levels"] == 1

    def test_save_no_path_raises(self):
        state = OBSState()
        state.set_session({})
        with pytest.raises(RuntimeError, match="No save path"):
            state.save()

    def test_modified_flag(self):
        state = OBSState()
        state.set_session({})
        assert state.status()["modified"] is False
        state.snapshot("change")
        assert state.status()["modified"] is True


# ════════════════════════════════════════════════════════════════
# Scene Tests
# ════════════════════════════════════════════════════════════════

class TestScenes:
    def test_create_scene_basic(self):
        s = fresh_state()
        scene = scenes_mod.create_scene(s, "Gaming")
        assert scene["name"] == "Gaming"
        assert scene["index"] == 0
        assert scene["sources"] == []

    def test_create_scene_sets_active(self):
        s = fresh_state()
        scenes_mod.create_scene(s, "First")
        assert s["active_scene"] == "First"

    def test_second_scene_does_not_override_active(self):
        s = fresh_state()
        scenes_mod.create_scene(s, "A")
        scenes_mod.create_scene(s, "B")
        assert s["active_scene"] == "A"

    def test_create_scene_empty_name_raises(self):
        s = fresh_state()
        with pytest.raises(ValueError, match="cannot be empty"):
            scenes_mod.create_scene(s, "")

    def test_create_scene_duplicate_raises(self):
        s = state_with_scene("Main")
        with pytest.raises(ValueError, match="already exists"):
            scenes_mod.create_scene(s, "Main")

    def test_get_scene(self):
        s = state_with_scene("Cam")
        scene = scenes_mod.get_scene(s, "Cam")
        assert scene["name"] == "Cam"

    def test_get_scene_not_found_raises(self):
        s = fresh_state()
        with pytest.raises(KeyError, match="not found"):
            scenes_mod.get_scene(s, "Missing")

    def test_list_scenes_empty(self):
        s = fresh_state()
        assert scenes_mod.list_scenes(s) == []

    def test_list_scenes(self):
        s = fresh_state()
        scenes_mod.create_scene(s, "A")
        scenes_mod.create_scene(s, "B")
        names = [sc["name"] for sc in scenes_mod.list_scenes(s)]
        assert names == ["A", "B"]

    def test_remove_scene(self):
        s = fresh_state()
        scenes_mod.create_scene(s, "A")
        scenes_mod.create_scene(s, "B")
        removed = scenes_mod.remove_scene(s, "A")
        assert removed["name"] == "A"
        assert len(s["scenes"]) == 1

    def test_remove_scene_not_found_raises(self):
        s = fresh_state()
        with pytest.raises(KeyError, match="not found"):
            scenes_mod.remove_scene(s, "Ghost")

    def test_remove_scene_reindexes(self):
        s = fresh_state()
        scenes_mod.create_scene(s, "A")
        scenes_mod.create_scene(s, "B")
        scenes_mod.create_scene(s, "C")
        scenes_mod.remove_scene(s, "A")
        assert s["scenes"][0]["index"] == 0
        assert s["scenes"][1]["index"] == 1

    def test_remove_active_scene_switches_active(self):
        s = fresh_state()
        scenes_mod.create_scene(s, "A")
        scenes_mod.create_scene(s, "B")
        # A is active; remove A
        scenes_mod.remove_scene(s, "A")
        assert s["active_scene"] == "B"

    def test_remove_last_scene_clears_active(self):
        s = fresh_state()
        scenes_mod.create_scene(s, "Only")
        scenes_mod.remove_scene(s, "Only")
        assert s["active_scene"] is None

    def test_switch_scene(self):
        s = fresh_state()
        scenes_mod.create_scene(s, "A")
        scenes_mod.create_scene(s, "B")
        result = scenes_mod.switch_scene(s, "B")
        assert result["switched_to"] == "B"
        assert s["active_scene"] == "B"

    def test_switch_scene_not_found_raises(self):
        s = fresh_state()
        with pytest.raises(KeyError):
            scenes_mod.switch_scene(s, "Ghost")

    def test_get_active_scene(self):
        s = state_with_scene("Live")
        assert scenes_mod.get_active_scene(s) == "Live"

    def test_get_active_scene_none(self):
        s = fresh_state()
        assert scenes_mod.get_active_scene(s) is None

    def test_rename_scene(self):
        s = state_with_scene("Old")
        renamed = scenes_mod.rename_scene(s, "Old", "New")
        assert renamed["name"] == "New"
        # Should find by new name
        scenes_mod.get_scene(s, "New")

    def test_rename_scene_updates_active(self):
        s = state_with_scene("OldName")
        scenes_mod.rename_scene(s, "OldName", "NewName")
        assert s["active_scene"] == "NewName"

    def test_rename_scene_empty_new_name_raises(self):
        s = state_with_scene("Scene")
        with pytest.raises(ValueError, match="cannot be empty"):
            scenes_mod.rename_scene(s, "Scene", "")

    def test_rename_scene_duplicate_raises(self):
        s = fresh_state()
        scenes_mod.create_scene(s, "A")
        scenes_mod.create_scene(s, "B")
        with pytest.raises(ValueError, match="already exists"):
            scenes_mod.rename_scene(s, "A", "B")

    def test_duplicate_scene(self):
        s = state_with_scene("Original")
        sources_mod.add_source(s, "Original", "display_capture", "Screen")
        dup = scenes_mod.duplicate_scene(s, "Original", "Copy")
        assert dup["name"] == "Copy"
        assert len(dup["sources"]) == 1
        assert len(s["scenes"]) == 2

    def test_duplicate_scene_is_deep_copy(self):
        s = state_with_scene("Orig")
        sources_mod.add_source(s, "Orig", "image", "Img")
        scenes_mod.duplicate_scene(s, "Orig", "Dup")
        # Modify original; duplicate should not change
        s["scenes"][0]["sources"][0]["name"] = "Changed"
        assert s["scenes"][1]["sources"][0]["name"] == "Img"

    def test_duplicate_scene_duplicate_name_raises(self):
        s = fresh_state()
        scenes_mod.create_scene(s, "A")
        scenes_mod.create_scene(s, "B")
        with pytest.raises(ValueError, match="already exists"):
            scenes_mod.duplicate_scene(s, "A", "B")


# ════════════════════════════════════════════════════════════════
# Source Tests
# ════════════════════════════════════════════════════════════════

class TestSources:
    def test_add_source(self):
        s = state_with_scene()
        src = sources_mod.add_source(s, "Main", "display_capture", "Screen")
        assert src["name"] == "Screen"
        assert src["type"] == "display_capture"
        assert src["visible"] is True
        assert src["muted"] is False

    def test_add_source_invalid_type_raises(self):
        s = state_with_scene()
        with pytest.raises(ValueError, match="Unknown source type"):
            sources_mod.add_source(s, "Main", "invalid_type", "Bad")

    def test_add_source_all_valid_types(self):
        s = state_with_scene()
        for t in sources_mod.SOURCE_TYPES:
            sources_mod.add_source(s, "Main", t, f"src_{t}")
        assert len(s["scenes"][0]["sources"]) == len(sources_mod.SOURCE_TYPES)

    def test_add_source_to_nonexistent_scene_raises(self):
        s = fresh_state()
        with pytest.raises(KeyError):
            sources_mod.add_source(s, "Ghost", "image", "Img")

    def test_remove_source(self):
        s = state_with_source()
        removed = sources_mod.remove_source(s, "Main", "Screen")
        assert removed["name"] == "Screen"
        assert len(s["scenes"][0]["sources"]) == 0

    def test_remove_source_not_found_raises(self):
        s = state_with_scene()
        with pytest.raises(KeyError, match="not found"):
            sources_mod.remove_source(s, "Main", "Ghost")

    def test_remove_source_reindexes(self):
        s = state_with_scene()
        sources_mod.add_source(s, "Main", "image", "A")
        sources_mod.add_source(s, "Main", "image", "B")
        sources_mod.add_source(s, "Main", "image", "C")
        sources_mod.remove_source(s, "Main", "A")
        assert s["scenes"][0]["sources"][0]["index"] == 0
        assert s["scenes"][0]["sources"][1]["index"] == 1

    def test_get_source(self):
        s = state_with_source()
        src = sources_mod.get_source(s, "Main", "Screen")
        assert src["name"] == "Screen"

    def test_get_source_not_found_raises(self):
        s = state_with_scene()
        with pytest.raises(KeyError, match="not found"):
            sources_mod.get_source(s, "Main", "Missing")

    def test_list_sources_empty(self):
        s = state_with_scene()
        assert sources_mod.list_sources(s, "Main") == []

    def test_list_sources(self):
        s = state_with_scene()
        sources_mod.add_source(s, "Main", "image", "A")
        sources_mod.add_source(s, "Main", "browser", "B")
        srcs = sources_mod.list_sources(s, "Main")
        assert len(srcs) == 2

    def test_set_source_visibility_hide(self):
        s = state_with_source()
        result = sources_mod.set_source_visibility(s, "Main", "Screen", False)
        assert result["visible"] is False

    def test_set_source_visibility_show(self):
        s = state_with_source()
        sources_mod.set_source_visibility(s, "Main", "Screen", False)
        result = sources_mod.set_source_visibility(s, "Main", "Screen", True)
        assert result["visible"] is True

    def test_set_source_position(self):
        s = state_with_source()
        result = sources_mod.set_source_position(s, "Main", "Screen", 100, 200)
        assert result["x"] == 100
        assert result["y"] == 200

    def test_set_source_size(self):
        s = state_with_source()
        result = sources_mod.set_source_size(s, "Main", "Screen", 1280, 720)
        assert result["width"] == 1280
        assert result["height"] == 720

    def test_set_source_size_invalid_raises(self):
        s = state_with_source()
        with pytest.raises(ValueError, match="must be positive"):
            sources_mod.set_source_size(s, "Main", "Screen", -100, 720)

    def test_set_source_size_zero_raises(self):
        s = state_with_source()
        with pytest.raises(ValueError):
            sources_mod.set_source_size(s, "Main", "Screen", 0, 720)

    def test_mute_source(self):
        s = state_with_source()
        result = sources_mod.mute_source(s, "Main", "Screen", True)
        assert result["muted"] is True

    def test_unmute_source(self):
        s = state_with_source()
        sources_mod.mute_source(s, "Main", "Screen", True)
        result = sources_mod.mute_source(s, "Main", "Screen", False)
        assert result["muted"] is False

    def test_configure_source(self):
        s = state_with_source()
        result = sources_mod.configure_source(s, "Main", "Screen", {"url": "http://example.com"})
        assert result["settings"]["url"] == "http://example.com"

    def test_configure_source_merges_settings(self):
        s = state_with_scene()
        sources_mod.add_source(s, "Main", "browser", "Web", settings={"url": "a"})
        sources_mod.configure_source(s, "Main", "Web", {"width": 800})
        src = sources_mod.get_source(s, "Main", "Web")
        assert src["settings"]["url"] == "a"
        assert src["settings"]["width"] == 800


# ════════════════════════════════════════════════════════════════
# Recording Tests
# ════════════════════════════════════════════════════════════════

class TestRecording:
    def test_start_recording(self):
        s = fresh_state()
        rec = recording_mod.start_recording(s)
        assert rec["active"] is True
        assert rec["paused"] is False

    def test_start_recording_default_path(self):
        s = fresh_state()
        rec = recording_mod.start_recording(s)
        assert "/tmp/" in rec["output_path"] or rec["output_path"]

    def test_start_recording_custom_path(self):
        s = fresh_state()
        rec = recording_mod.start_recording(s, "/home/user/video.mkv")
        assert rec["output_path"] == "/home/user/video.mkv"

    def test_start_recording_already_active_raises(self):
        s = fresh_state()
        recording_mod.start_recording(s)
        with pytest.raises(RuntimeError, match="already in progress"):
            recording_mod.start_recording(s)

    def test_stop_recording(self):
        s = fresh_state()
        recording_mod.start_recording(s)
        rec = recording_mod.stop_recording(s)
        assert rec["active"] is False

    def test_stop_recording_not_active_raises(self):
        s = fresh_state()
        with pytest.raises(RuntimeError, match="No active recording"):
            recording_mod.stop_recording(s)

    def test_stop_recording_has_duration(self):
        s = fresh_state()
        recording_mod.start_recording(s)
        rec = recording_mod.stop_recording(s)
        assert "duration" in rec
        assert rec["duration"] >= 0

    def test_pause_recording(self):
        s = fresh_state()
        recording_mod.start_recording(s)
        rec = recording_mod.pause_recording(s)
        assert rec["paused"] is True

    def test_pause_recording_not_active_raises(self):
        s = fresh_state()
        with pytest.raises(RuntimeError, match="No active recording"):
            recording_mod.pause_recording(s)

    def test_resume_recording(self):
        s = fresh_state()
        recording_mod.start_recording(s)
        recording_mod.pause_recording(s)
        rec = recording_mod.resume_recording(s)
        assert rec["paused"] is False

    def test_resume_recording_not_active_raises(self):
        s = fresh_state()
        with pytest.raises(RuntimeError, match="No active recording"):
            recording_mod.resume_recording(s)

    def test_get_recording_status_inactive(self):
        s = fresh_state()
        status = recording_mod.get_recording_status(s)
        assert status["active"] is False

    def test_get_recording_status_active(self):
        s = fresh_state()
        recording_mod.start_recording(s)
        status = recording_mod.get_recording_status(s)
        assert status["active"] is True
        assert "elapsed" in status

    def test_set_recording_output(self):
        s = fresh_state()
        result = recording_mod.set_recording_output(s, "/out/video.mp4", "mp4")
        assert result["output_path"] == "/out/video.mp4"
        assert result["format"] == "mp4"

    def test_set_recording_output_invalid_format_raises(self):
        s = fresh_state()
        with pytest.raises(ValueError, match="Unknown format"):
            recording_mod.set_recording_output(s, "/out/video.xyz", "xyz")

    def test_set_recording_output_all_formats(self):
        s = fresh_state()
        for fmt in recording_mod.RECORDING_FORMATS:
            recording_mod.set_recording_output(s, f"/out/v.{fmt}", fmt)


# ════════════════════════════════════════════════════════════════
# Streaming Tests
# ════════════════════════════════════════════════════════════════

class TestStreaming:
    def test_configure_stream_twitch(self):
        s = fresh_state()
        result = streaming_mod.configure_stream(s, "twitch", key="abc123")
        assert result["service"] == "twitch"
        assert result["configured"] is True

    def test_configure_stream_key_masked(self):
        s = fresh_state()
        streaming_mod.configure_stream(s, "twitch", key="secret")
        assert s["stream_config"]["key"] == "***"

    def test_configure_stream_no_key(self):
        s = fresh_state()
        streaming_mod.configure_stream(s, "youtube")
        assert s["stream_config"]["key"] == ""

    def test_configure_stream_invalid_service_raises(self):
        s = fresh_state()
        with pytest.raises(ValueError, match="Unknown service"):
            streaming_mod.configure_stream(s, "fake_service")

    def test_configure_stream_all_services(self):
        for svc in streaming_mod.STREAM_SERVICES:
            s = fresh_state()
            result = streaming_mod.configure_stream(s, svc)
            assert result["service"] == svc

    def test_start_streaming(self):
        s = fresh_state()
        streaming_mod.configure_stream(s, "twitch")
        stream = streaming_mod.start_streaming(s)
        assert stream["active"] is True

    def test_start_streaming_not_configured_raises(self):
        s = fresh_state()
        with pytest.raises(RuntimeError, match="not configured"):
            streaming_mod.start_streaming(s)

    def test_start_streaming_already_active_raises(self):
        s = fresh_state()
        streaming_mod.configure_stream(s, "twitch")
        streaming_mod.start_streaming(s)
        with pytest.raises(RuntimeError, match="Already streaming"):
            streaming_mod.start_streaming(s)

    def test_stop_streaming(self):
        s = fresh_state()
        streaming_mod.configure_stream(s, "twitch")
        streaming_mod.start_streaming(s)
        stream = streaming_mod.stop_streaming(s)
        assert stream["active"] is False

    def test_stop_streaming_not_active_raises(self):
        s = fresh_state()
        with pytest.raises(RuntimeError, match="Not streaming"):
            streaming_mod.stop_streaming(s)

    def test_stop_streaming_has_duration(self):
        s = fresh_state()
        streaming_mod.configure_stream(s, "youtube")
        streaming_mod.start_streaming(s)
        stream = streaming_mod.stop_streaming(s)
        assert "duration" in stream
        assert stream["duration"] >= 0

    def test_get_streaming_status_inactive(self):
        s = fresh_state()
        status = streaming_mod.get_streaming_status(s)
        assert status["active"] is False

    def test_get_streaming_status_active(self):
        s = fresh_state()
        streaming_mod.configure_stream(s, "kick")
        streaming_mod.start_streaming(s)
        status = streaming_mod.get_streaming_status(s)
        assert status["active"] is True
        assert "elapsed" in status

    def test_list_services(self):
        services = streaming_mod.list_services()
        assert "twitch" in services
        assert "youtube" in services
        assert "custom" in services
        assert len(services) >= 6


# ════════════════════════════════════════════════════════════════
# Filter Tests
# ════════════════════════════════════════════════════════════════

class TestFilters:
    def test_add_filter(self):
        s = state_with_source()
        flt = filters_mod.add_filter(s, "Main", "Screen", "color_correction", "ColorFix")
        assert flt["name"] == "ColorFix"
        assert flt["type"] == "color_correction"
        assert flt["enabled"] is True

    def test_add_filter_with_settings(self):
        s = state_with_source()
        flt = filters_mod.add_filter(
            s, "Main", "Screen", "gain", "GainFilter",
            settings={"db": 6}
        )
        assert flt["settings"]["db"] == 6

    def test_add_filter_invalid_type_raises(self):
        s = state_with_source()
        with pytest.raises(ValueError, match="Unknown filter type"):
            filters_mod.add_filter(s, "Main", "Screen", "invalid_filter", "Bad")

    def test_add_filter_to_nonexistent_source_raises(self):
        s = state_with_scene()
        with pytest.raises(KeyError):
            filters_mod.add_filter(s, "Main", "Ghost", "crop", "Crop")

    def test_add_multiple_filters(self):
        s = state_with_source()
        filters_mod.add_filter(s, "Main", "Screen", "color_correction", "CC")
        filters_mod.add_filter(s, "Main", "Screen", "sharpness", "Sharp")
        src = sources_mod.get_source(s, "Main", "Screen")
        assert len(src["filters"]) == 2

    def test_remove_filter(self):
        s = state_with_source()
        filters_mod.add_filter(s, "Main", "Screen", "crop", "MyCrop")
        removed = filters_mod.remove_filter(s, "Main", "Screen", "MyCrop")
        assert removed["name"] == "MyCrop"
        src = sources_mod.get_source(s, "Main", "Screen")
        assert len(src["filters"]) == 0

    def test_remove_filter_not_found_raises(self):
        s = state_with_source()
        with pytest.raises(KeyError, match="not found"):
            filters_mod.remove_filter(s, "Main", "Screen", "Ghost")

    def test_list_filter_types(self):
        types = filters_mod.list_filter_types()
        assert "color_correction" in types
        assert "noise_suppression" in types
        assert "compressor" in types
        assert len(types) >= 10

    def test_add_all_filter_types(self):
        s = state_with_source()
        for i, ftype in enumerate(filters_mod.FILTER_TYPES):
            filters_mod.add_filter(s, "Main", "Screen", ftype, f"f{i}")
        src = sources_mod.get_source(s, "Main", "Screen")
        assert len(src["filters"]) == len(filters_mod.FILTER_TYPES)

    def test_get_filter(self):
        s = state_with_source()
        filters_mod.add_filter(s, "Main", "Screen", "lut", "MyLUT")
        flt = filters_mod.get_filter(s, "Main", "Screen", "MyLUT")
        assert flt["type"] == "lut"

    def test_get_filter_not_found_raises(self):
        s = state_with_source()
        with pytest.raises(KeyError):
            filters_mod.get_filter(s, "Main", "Screen", "Missing")

    def test_list_filters(self):
        s = state_with_source()
        filters_mod.add_filter(s, "Main", "Screen", "crop", "C1")
        filters_mod.add_filter(s, "Main", "Screen", "gain", "G1")
        lst = filters_mod.list_filters(s, "Main", "Screen")
        assert len(lst) == 2

    def test_set_filter_enabled(self):
        s = state_with_source()
        filters_mod.add_filter(s, "Main", "Screen", "compressor", "Comp")
        result = filters_mod.set_filter_enabled(s, "Main", "Screen", "Comp", False)
        assert result["enabled"] is False

    def test_filter_enabled_toggle(self):
        s = state_with_source()
        filters_mod.add_filter(s, "Main", "Screen", "limiter", "Lim")
        filters_mod.set_filter_enabled(s, "Main", "Screen", "Lim", False)
        result = filters_mod.set_filter_enabled(s, "Main", "Screen", "Lim", True)
        assert result["enabled"] is True


# ════════════════════════════════════════════════════════════════
# Integration Tests
# ════════════════════════════════════════════════════════════════

class TestIntegration:
    def test_full_scene_source_filter_workflow(self):
        """Create scene, add source, add filter, check state integrity."""
        s = fresh_state()
        scenes_mod.create_scene(s, "Gameplay")
        sources_mod.add_source(s, "Gameplay", "game_capture", "OBS")
        filters_mod.add_filter(s, "Gameplay", "OBS", "sharpness", "Sharp")
        src = sources_mod.get_source(s, "Gameplay", "OBS")
        assert len(src["filters"]) == 1
        assert src["filters"][0]["name"] == "Sharp"

    def test_recording_and_streaming_independent(self):
        """Recording and streaming are independent state keys."""
        s = fresh_state()
        recording_mod.start_recording(s)
        streaming_mod.configure_stream(s, "twitch")
        streaming_mod.start_streaming(s)
        assert s["recording"]["active"] is True
        assert s["streaming"]["active"] is True

    def test_undo_after_scene_create(self):
        """OBSState snapshot/undo preserves scene creation."""
        state = OBSState()
        session = fresh_state()
        state.set_session(session)
        state.snapshot("before scene")
        scenes_mod.create_scene(state.session, "New")
        assert len(state.session["scenes"]) == 1
        state.undo()
        assert len(state.session["scenes"]) == 0

    def test_scene_source_count_after_operations(self):
        """Multiple add/remove operations result in correct counts."""
        s = fresh_state()
        scenes_mod.create_scene(s, "S1")
        for i in range(5):
            sources_mod.add_source(s, "S1", "image", f"img{i}")
        sources_mod.remove_source(s, "S1", "img2")
        assert len(sources_mod.list_sources(s, "S1")) == 4

    def test_switch_active_scene_persists(self):
        s = fresh_state()
        scenes_mod.create_scene(s, "Alpha")
        scenes_mod.create_scene(s, "Beta")
        scenes_mod.create_scene(s, "Gamma")
        scenes_mod.switch_scene(s, "Gamma")
        assert scenes_mod.get_active_scene(s) == "Gamma"
