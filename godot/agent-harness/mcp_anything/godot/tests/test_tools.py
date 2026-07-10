"""Tests for Godot MCP server harness."""
import pytest
from mcp_anything.godot.state import GodotState
from mcp_anything.godot.core import project as proj_mod
from mcp_anything.godot.core import scenes as scene_mod
from mcp_anything.godot.core import nodes as node_mod
from mcp_anything.godot.core import scripts as script_mod
from mcp_anything.godot.core import export as export_mod


# ── State tests ──────────────────────────────────────────────────
class TestGodotState:
    def test_initial_empty(self):
        s = GodotState()
        assert not s.has_project()

    def test_set_project(self):
        s = GodotState()
        s.set_project({"name": "Test"})
        assert s.has_project()
        assert s.project["name"] == "Test"

    def test_snapshot_undo(self):
        s = GodotState()
        s.set_project({"name": "A"})
        s.snapshot("before change")
        s.project["name"] = "B"
        s.undo()
        assert s.project["name"] == "A"

    def test_undo_empty_raises(self):
        s = GodotState()
        with pytest.raises(RuntimeError):
            s.undo()

    def test_redo_empty_raises(self):
        s = GodotState()
        with pytest.raises(RuntimeError):
            s.redo()

    def test_snapshot_redo(self):
        s = GodotState()
        s.set_project({"name": "A"})
        s.snapshot("before")
        s.project["name"] = "B"
        s.undo()
        s.redo()
        assert s.project["name"] == "B"

    def test_new_snapshot_clears_redo(self):
        s = GodotState()
        s.set_project({"val": 1})
        s.snapshot("a")
        s.project["val"] = 2
        s.undo()
        s.snapshot("b")
        s.project["val"] = 3
        with pytest.raises(RuntimeError):
            s.redo()

    def test_status(self):
        s = GodotState()
        s.set_project({"name": "Test"})
        st = s.status()
        assert st["has_project"] is True
        assert st["undo_levels"] == 0

    def test_active_scene_none_when_no_scenes(self):
        s = GodotState()
        s.set_project({"name": "P", "scenes": []})
        assert s.active_scene() is None

    def test_set_active_scene(self):
        s = GodotState()
        s.set_project({"name": "P", "scenes": [{"index": 0, "name": "S0"}, {"index": 1, "name": "S1"}]})
        s.set_active_scene(1)
        assert s.active_scene()["name"] == "S1"


# ── Project tests ────────────────────────────────────────────────
class TestProject:
    def test_create_basic(self):
        p = proj_mod.create_project("MyGame")
        assert p["name"] == "MyGame"
        assert p["godot_version"] == "4.3"
        assert p["renderer"] == "forward_plus"

    def test_create_with_version(self):
        p = proj_mod.create_project("Game", version="4.1", renderer="mobile")
        assert p["version" if "version" in p else "godot_version"] == "4.1"
        assert p["renderer"] == "mobile"

    def test_create_invalid_renderer(self):
        with pytest.raises(ValueError, match="Unknown renderer"):
            proj_mod.create_project("Game", renderer="invalid")

    def test_create_empty_name(self):
        with pytest.raises(ValueError):
            proj_mod.create_project("")

    def test_get_info(self):
        p = proj_mod.create_project("Info")
        info = proj_mod.get_project_info(p)
        assert info["name"] == "Info"
        assert info["scene_count"] == 0
        assert info["script_count"] == 0

    def test_get_info_with_scenes(self):
        p = proj_mod.create_project("WithScenes")
        scene_mod.create_scene(p, "Level1")
        info = proj_mod.get_project_info(p)
        assert info["scene_count"] == 1

    def test_update_setting(self):
        p = proj_mod.create_project("Settings")
        result = proj_mod.update_setting(p, "display/window/size/width", 2560)
        assert result["value"] == 2560
        assert p["settings"]["display/window/size/width"] == 2560

    def test_all_renderer_options(self):
        for r in ["forward_plus", "mobile", "gl_compatibility"]:
            p = proj_mod.create_project("R", renderer=r)
            assert p["renderer"] == r


# ── Scene tests ──────────────────────────────────────────────────
class TestScenes:
    def _project(self):
        return proj_mod.create_project("SceneTest")

    def test_create_2d_scene(self):
        p = self._project()
        s = scene_mod.create_scene(p, "Level", "2d")
        assert s["name"] == "Level"
        assert s["type"] == "2d"
        assert s["root"]["type"] == "Node2D"

    def test_create_3d_scene(self):
        p = self._project()
        s = scene_mod.create_scene(p, "World", "3d")
        assert s["root"]["type"] == "Node3D"

    def test_create_ui_scene(self):
        p = self._project()
        s = scene_mod.create_scene(p, "HUD", "ui")
        assert s["root"]["type"] == "Control"

    def test_create_empty_scene(self):
        p = self._project()
        s = scene_mod.create_scene(p, "Empty", "empty")
        assert s["root"]["type"] == "Node"

    def test_invalid_scene_type(self):
        p = self._project()
        with pytest.raises(ValueError, match="Unknown scene type"):
            scene_mod.create_scene(p, "Bad", "invalid")

    def test_empty_name_raises(self):
        p = self._project()
        with pytest.raises(ValueError):
            scene_mod.create_scene(p, "")

    def test_first_scene_is_main(self):
        p = self._project()
        s = scene_mod.create_scene(p, "Main", "2d")
        assert s["is_main"] is True

    def test_second_scene_not_main(self):
        p = self._project()
        scene_mod.create_scene(p, "Main", "2d")
        s2 = scene_mod.create_scene(p, "Level2", "2d")
        assert s2["is_main"] is False

    def test_list_scenes(self):
        p = self._project()
        scene_mod.create_scene(p, "S1")
        scene_mod.create_scene(p, "S2")
        assert len(scene_mod.list_scenes(p)) == 2

    def test_remove_scene(self):
        p = self._project()
        scene_mod.create_scene(p, "S1")
        scene_mod.create_scene(p, "S2")
        scene_mod.remove_scene(p, 0)
        scenes = scene_mod.list_scenes(p)
        assert len(scenes) == 1
        assert scenes[0]["index"] == 0  # re-indexed

    def test_remove_out_of_range(self):
        p = self._project()
        with pytest.raises(IndexError):
            scene_mod.remove_scene(p, 5)

    def test_set_main_scene(self):
        p = self._project()
        scene_mod.create_scene(p, "Main")
        scene_mod.create_scene(p, "Level")
        scene_mod.set_main_scene(p, 1)
        assert p["scenes"][1]["is_main"] is True
        assert p["scenes"][0]["is_main"] is False
        assert "Level" in p["settings"]["application/run/main_scene"]

    def test_custom_root_node(self):
        p = self._project()
        s = scene_mod.create_scene(p, "Player", "2d", root_node="CharacterBody2D")
        assert s["root"]["type"] == "CharacterBody2D"

    def test_get_scene(self):
        p = self._project()
        scene_mod.create_scene(p, "S1")
        scene_mod.create_scene(p, "S2")
        s = scene_mod.get_scene(p, 1)
        assert s["name"] == "S2"

    def test_get_scene_out_of_range(self):
        p = self._project()
        with pytest.raises(IndexError):
            scene_mod.get_scene(p, 0)

    def test_first_scene_sets_main_scene_setting(self):
        p = self._project()
        s = scene_mod.create_scene(p, "Main")
        assert p["settings"]["application/run/main_scene"] == s["path"]


# ── Node tests ───────────────────────────────────────────────────
class TestNodes:
    def _scene(self):
        p = proj_mod.create_project("NodeTest")
        return scene_mod.create_scene(p, "Level", "2d")

    def test_add_node(self):
        s = self._scene()
        n = node_mod.add_node(s, "Sprite2D")
        assert n["type"] == "Sprite2D"
        assert n["index"] == 0

    def test_add_node_with_name(self):
        s = self._scene()
        n = node_mod.add_node(s, "Label", name="ScoreLabel")
        assert n["name"] == "ScoreLabel"

    def test_add_node_empty_type_raises(self):
        s = self._scene()
        with pytest.raises(ValueError):
            node_mod.add_node(s, "")

    def test_add_multiple_nodes(self):
        s = self._scene()
        node_mod.add_node(s, "Sprite2D")
        node_mod.add_node(s, "CollisionShape2D")
        node_mod.add_node(s, "Camera2D")
        assert len(node_mod.list_nodes(s)) == 3

    def test_remove_node(self):
        s = self._scene()
        node_mod.add_node(s, "A")
        node_mod.add_node(s, "B")
        node_mod.remove_node(s, 0)
        nodes = node_mod.list_nodes(s)
        assert len(nodes) == 1
        assert nodes[0]["index"] == 0  # re-indexed

    def test_remove_out_of_range(self):
        s = self._scene()
        with pytest.raises(IndexError):
            node_mod.remove_node(s, 0)

    def test_get_node(self):
        s = self._scene()
        node_mod.add_node(s, "Label", name="MyLabel")
        n = node_mod.get_node(s, 0)
        assert n["name"] == "MyLabel"

    def test_set_property(self):
        s = self._scene()
        node_mod.add_node(s, "Label")
        node_mod.set_property(s, 0, "text", "Hello World")
        assert node_mod.get_node(s, 0)["properties"]["text"] == "Hello World"

    def test_attach_script(self):
        s = self._scene()
        node_mod.add_node(s, "CharacterBody2D", name="Player")
        node_mod.attach_script(s, 0, "res://scripts/Player.gd")
        assert node_mod.get_node(s, 0)["script"] == "res://scripts/Player.gd"

    def test_add_to_group(self):
        s = self._scene()
        node_mod.add_node(s, "Area2D", name="Enemy")
        node_mod.add_to_group(s, 0, "enemies")
        assert "enemies" in node_mod.get_node(s, 0)["groups"]

    def test_add_to_group_no_duplicates(self):
        s = self._scene()
        node_mod.add_node(s, "Area2D")
        node_mod.add_to_group(s, 0, "enemies")
        node_mod.add_to_group(s, 0, "enemies")
        assert node_mod.get_node(s, 0)["groups"].count("enemies") == 1

    def test_rename_node(self):
        s = self._scene()
        node_mod.add_node(s, "Node2D", name="OldName")
        node_mod.rename_node(s, 0, "NewName")
        assert node_mod.get_node(s, 0)["name"] == "NewName"

    def test_rename_empty_raises(self):
        s = self._scene()
        node_mod.add_node(s, "Node2D")
        with pytest.raises(ValueError):
            node_mod.rename_node(s, 0, "")

    def test_list_nodes_empty(self):
        s = self._scene()
        assert node_mod.list_nodes(s) == []

    def test_auto_index_on_add(self):
        s = self._scene()
        for i in range(5):
            n = node_mod.add_node(s, f"Node{i}")
            assert n["index"] == i


# ── Script tests ─────────────────────────────────────────────────
class TestScripts:
    def _project(self):
        return proj_mod.create_project("ScriptTest")

    def test_create_default(self):
        p = self._project()
        s = script_mod.create_script(p, "MyScript")
        assert s["name"] == "MyScript"
        assert "extends Node2D" in s["code"]
        assert s["path"] == "res://scripts/MyScript.gd"

    def test_create_player_controller(self):
        p = self._project()
        s = script_mod.create_script(p, "Player", extends="CharacterBody2D", template="player_controller")
        assert "speed" in s["code"]
        assert "jump_velocity" in s["code"]

    def test_create_enemy(self):
        p = self._project()
        s = script_mod.create_script(p, "Enemy", template="enemy")
        assert "health" in s["code"]
        assert "take_damage" in s["code"]

    def test_create_singleton(self):
        p = self._project()
        s = script_mod.create_script(p, "GameData", template="singleton")
        assert "save" in s["code"]
        assert "load_data" in s["code"]

    def test_create_state_machine(self):
        p = self._project()
        s = script_mod.create_script(p, "StateMachine", template="state_machine")
        assert "state" in s["code"]
        assert "transition" in s["code"]

    def test_invalid_template(self):
        p = self._project()
        with pytest.raises(ValueError, match="Unknown template"):
            script_mod.create_script(p, "Bad", template="invalid")

    def test_empty_name_raises(self):
        p = self._project()
        with pytest.raises(ValueError):
            script_mod.create_script(p, "")

    def test_list_scripts(self):
        p = self._project()
        script_mod.create_script(p, "A")
        script_mod.create_script(p, "B")
        assert len(script_mod.list_scripts(p)) == 2

    def test_set_code(self):
        p = self._project()
        script_mod.create_script(p, "Custom")
        new_code = "extends Node\nfunc greet(): print('hello')"
        script_mod.set_code(p, 0, new_code)
        assert script_mod.get_script(p, 0)["code"] == new_code

    def test_remove_script(self):
        p = self._project()
        script_mod.create_script(p, "A")
        script_mod.create_script(p, "B")
        script_mod.remove_script(p, 0)
        scripts = script_mod.list_scripts(p)
        assert len(scripts) == 1
        assert scripts[0]["index"] == 0

    def test_remove_out_of_range(self):
        p = self._project()
        with pytest.raises(IndexError):
            script_mod.remove_script(p, 0)

    def test_get_script(self):
        p = self._project()
        script_mod.create_script(p, "Player")
        s = script_mod.get_script(p, 0)
        assert s["name"] == "Player"

    def test_multiple_scripts(self):
        p = self._project()
        for name in ["Player", "Enemy", "GameManager", "UI", "Weapon"]:
            script_mod.create_script(p, name)
        assert len(script_mod.list_scripts(p)) == 5


# ── Export tests ─────────────────────────────────────────────────
class TestExport:
    def _project(self):
        return proj_mod.create_project("ExportTest")

    def test_add_windows_preset(self):
        p = self._project()
        preset = export_mod.add_export_preset(p, "windows")
        assert preset["platform"] == "windows"
        assert preset["enabled"] is True

    def test_add_all_platforms(self):
        p = self._project()
        for platform in export_mod.list_platforms():
            export_mod.add_export_preset(p, platform)
        assert len(export_mod.list_presets(p)) == len(export_mod.list_platforms())

    def test_invalid_platform(self):
        p = self._project()
        with pytest.raises(ValueError, match="Unknown platform"):
            export_mod.add_export_preset(p, "playstation")

    def test_custom_preset_name(self):
        p = self._project()
        preset = export_mod.add_export_preset(p, "android", name="Android Release")
        assert preset["name"] == "Android Release"

    def test_list_presets_empty(self):
        p = self._project()
        assert export_mod.list_presets(p) == []

    def test_remove_preset(self):
        p = self._project()
        export_mod.add_export_preset(p, "windows")
        export_mod.add_export_preset(p, "linux")
        export_mod.remove_preset(p, 0)
        presets = export_mod.list_presets(p)
        assert len(presets) == 1
        assert presets[0]["index"] == 0

    def test_remove_out_of_range(self):
        p = self._project()
        with pytest.raises(IndexError):
            export_mod.remove_preset(p, 0)

    def test_generate_command(self):
        p = self._project()
        export_mod.add_export_preset(p, "windows", name="Windows64")
        result = export_mod.generate_export_command(p, 0, "/tmp/game.exe")
        assert "godot" in result["command"]
        assert "Windows64" in result["command"]
        assert result["platform"] == "windows"

    def test_list_platforms(self):
        platforms = export_mod.list_platforms()
        assert "windows" in platforms
        assert "android" in platforms
        assert "web" in platforms
        assert len(platforms) >= 6
