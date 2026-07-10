"""Tests for Unity MCP server harness."""
import pytest
from mcp_anything.unity.state import UnityState
from mcp_anything.unity.core import project as proj_mod
from mcp_anything.unity.core import scenes as scene_mod
from mcp_anything.unity.core import gameobjects as go_mod
from mcp_anything.unity.core import components as comp_mod
from mcp_anything.unity.core import scripts as script_mod
from mcp_anything.unity.core import build as build_mod


class TestUnityState:
    def test_initial(self):
        s = UnityState()
        assert not s.has_project()

    def test_set_project(self):
        s = UnityState()
        s.set_project({"name": "T"})
        assert s.has_project()

    def test_undo(self):
        s = UnityState()
        s.set_project({"val": 1})
        s.snapshot("before")
        s.project["val"] = 2
        s.undo()
        assert s.project["val"] == 1

    def test_undo_empty(self):
        s = UnityState()
        with pytest.raises(RuntimeError):
            s.undo()

    def test_redo(self):
        s = UnityState()
        s.set_project({"val": 1})
        s.snapshot("before")
        s.project["val"] = 2
        s.undo()
        s.redo()
        assert s.project["val"] == 2

    def test_redo_empty(self):
        s = UnityState()
        with pytest.raises(RuntimeError):
            s.redo()

    def test_status(self):
        s = UnityState()
        s.set_project({"name": "T"})
        st = s.status()
        assert st["has_project"] is True

    def test_active_scene_none(self):
        s = UnityState()
        s.set_project({"scenes": []})
        assert s.active_scene() is None

    def test_active_scene_first(self):
        s = UnityState()
        s.set_project({"scenes": [{"index": 0, "name": "S0"}]})
        assert s.active_scene()["name"] == "S0"

    def test_set_active_scene(self):
        s = UnityState()
        s.set_project({"scenes": [{"index": 0}, {"index": 1, "name": "S1"}]})
        s.set_active_scene(1)
        assert s.active_scene()["name"] == "S1"


class TestProject:
    def test_create(self):
        p = proj_mod.create_project("MyGame")
        assert p["name"] == "MyGame"
        assert p["render_pipeline"] == "urp"

    def test_invalid_pipeline(self):
        with pytest.raises(ValueError):
            proj_mod.create_project("Bad", render_pipeline="vulkan")

    def test_empty_name(self):
        with pytest.raises(ValueError):
            proj_mod.create_project("")

    def test_all_pipelines(self):
        for rp in ["builtin", "urp", "hdrp"]:
            p = proj_mod.create_project("X", render_pipeline=rp)
            assert p["render_pipeline"] == rp

    def test_info(self):
        p = proj_mod.create_project("Info")
        info = proj_mod.get_project_info(p)
        assert info["scene_count"] == 0
        assert info["script_count"] == 0

    def test_add_package(self):
        p = proj_mod.create_project("Pkg")
        pkg = proj_mod.add_package(p, "com.unity.cinemachine", "3.0.0")
        assert pkg["name"] == "com.unity.cinemachine"
        assert len(proj_mod.list_packages(p)) == 1

    def test_add_package_updates_version(self):
        p = proj_mod.create_project("Pkg")
        proj_mod.add_package(p, "com.unity.cinemachine", "2.0.0")
        proj_mod.add_package(p, "com.unity.cinemachine", "3.0.0")
        assert len(proj_mod.list_packages(p)) == 1
        assert proj_mod.list_packages(p)[0]["version"] == "3.0.0"

    def test_update_player_setting(self):
        p = proj_mod.create_project("Settings")
        proj_mod.update_player_setting(p, "companyName", "Acme")
        assert p["player_settings"]["companyName"] == "Acme"


class TestScenes:
    def _p(self):
        return proj_mod.create_project("SceneTest")

    def test_create(self):
        p = self._p()
        s = scene_mod.create_scene(p, "Level1")
        assert s["name"] == "Level1"
        assert s["path"] == "Assets/Scenes/Level1.unity"

    def test_empty_name(self):
        p = self._p()
        with pytest.raises(ValueError):
            scene_mod.create_scene(p, "")

    def test_first_scene_active(self):
        p = self._p()
        s = scene_mod.create_scene(p, "Main")
        assert s["active"] is True

    def test_second_not_active(self):
        p = self._p()
        scene_mod.create_scene(p, "Main")
        s2 = scene_mod.create_scene(p, "Level2")
        assert s2["active"] is False

    def test_list(self):
        p = self._p()
        scene_mod.create_scene(p, "A")
        scene_mod.create_scene(p, "B")
        assert len(scene_mod.list_scenes(p)) == 2

    def test_remove(self):
        p = self._p()
        scene_mod.create_scene(p, "A")
        scene_mod.create_scene(p, "B")
        scene_mod.remove_scene(p, 0)
        scenes = scene_mod.list_scenes(p)
        assert len(scenes) == 1
        assert scenes[0]["index"] == 0

    def test_remove_out_of_range(self):
        p = self._p()
        with pytest.raises(IndexError):
            scene_mod.remove_scene(p, 5)

    def test_set_active_scene(self):
        p = self._p()
        scene_mod.create_scene(p, "A")
        scene_mod.create_scene(p, "B")
        scene_mod.set_active_scene(p, 1)
        assert p["scenes"][1]["active"] is True
        assert p["scenes"][0]["active"] is False

    def test_first_scene_in_build_settings(self):
        p = self._p()
        s = scene_mod.create_scene(p, "Main")
        assert s["path"] in p["build_settings"]["scenes"]

    def test_custom_path(self):
        p = self._p()
        s = scene_mod.create_scene(p, "X", path="Assets/Levels/X.unity")
        assert s["path"] == "Assets/Levels/X.unity"


class TestGameObjects:
    def _scene(self):
        p = proj_mod.create_project("GOTest")
        return scene_mod.create_scene(p, "Main")

    def test_create_empty(self):
        s = self._scene()
        go = go_mod.create_gameobject(s, "MyGO")
        assert go["name"] == "MyGO"
        assert go["primitive"] == "empty"

    def test_create_cube(self):
        s = self._scene()
        go = go_mod.create_gameobject(s, "Ground", primitive="cube")
        assert go["primitive"] == "cube"

    def test_invalid_primitive(self):
        s = self._scene()
        with pytest.raises(ValueError):
            go_mod.create_gameobject(s, "X", primitive="invalid")

    def test_empty_name_raises(self):
        s = self._scene()
        with pytest.raises(ValueError):
            go_mod.create_gameobject(s, "")

    def test_all_primitives(self):
        s = self._scene()
        for prim in go_mod.PRIMITIVE_TYPES:
            go_mod.create_gameobject(s, f"GO_{prim}", primitive=prim)
        assert len(go_mod.list_gameobjects(s)) == len(go_mod.PRIMITIVE_TYPES)

    def test_list(self):
        s = self._scene()
        go_mod.create_gameobject(s, "A")
        go_mod.create_gameobject(s, "B")
        assert len(go_mod.list_gameobjects(s)) == 2

    def test_remove(self):
        s = self._scene()
        go_mod.create_gameobject(s, "A")
        go_mod.create_gameobject(s, "B")
        go_mod.remove_gameobject(s, 0)
        gos = go_mod.list_gameobjects(s)
        assert len(gos) == 1
        assert gos[0]["index"] == 0

    def test_set_transform(self):
        s = self._scene()
        go_mod.create_gameobject(s, "X")
        go_mod.set_transform(s, 0, position=[1, 2, 3])
        assert go_mod.get_gameobject(s, 0)["transform"]["position"] == [1, 2, 3]

    def test_set_active_false(self):
        s = self._scene()
        go_mod.create_gameobject(s, "X")
        go_mod.set_active(s, 0, False)
        assert go_mod.get_gameobject(s, 0)["active"] is False

    def test_set_tag(self):
        s = self._scene()
        go_mod.create_gameobject(s, "Hero")
        go_mod.set_tag(s, 0, "Player")
        assert go_mod.get_gameobject(s, 0)["tag"] == "Player"

    def test_with_position(self):
        s = self._scene()
        go = go_mod.create_gameobject(s, "X", position=[5, 0, 3])
        assert go["transform"]["position"] == [5, 0, 3]


class TestComponents:
    def _scene_with_go(self):
        p = proj_mod.create_project("CompTest")
        s = scene_mod.create_scene(p, "Main")
        go_mod.create_gameobject(s, "Player")
        return s

    def test_add_rigidbody(self):
        s = self._scene_with_go()
        comp = comp_mod.add_component(s, 0, "Rigidbody")
        assert comp["type"] == "Rigidbody"
        assert comp["settings"]["mass"] == 1.0

    def test_add_box_collider(self):
        s = self._scene_with_go()
        comp = comp_mod.add_component(s, 0, "BoxCollider")
        assert comp["type"] == "BoxCollider"

    def test_duplicate_rigidbody_raises(self):
        s = self._scene_with_go()
        comp_mod.add_component(s, 0, "Rigidbody")
        with pytest.raises(ValueError, match="duplicate"):
            comp_mod.add_component(s, 0, "Rigidbody")

    def test_list_components(self):
        s = self._scene_with_go()
        comp_mod.add_component(s, 0, "Rigidbody")
        comp_mod.add_component(s, 0, "BoxCollider")
        assert len(comp_mod.list_components(s, 0)) == 2

    def test_remove_component(self):
        s = self._scene_with_go()
        comp_mod.add_component(s, 0, "Rigidbody")
        comp_mod.remove_component(s, 0, "Rigidbody")
        assert len(comp_mod.list_components(s, 0)) == 0

    def test_remove_not_found(self):
        s = self._scene_with_go()
        with pytest.raises(KeyError):
            comp_mod.remove_component(s, 0, "Rigidbody")

    def test_configure_component(self):
        s = self._scene_with_go()
        comp_mod.add_component(s, 0, "Rigidbody")
        comp_mod.configure_component(s, 0, "Rigidbody", {"mass": 5.0})
        comps = comp_mod.list_components(s, 0)
        assert comps[0]["settings"]["mass"] == 5.0

    def test_list_available(self):
        available = comp_mod.list_available()
        assert "Rigidbody" in available
        assert "Camera" in available
        assert len(available) > 10

    def test_audio_source_defaults(self):
        s = self._scene_with_go()
        comp = comp_mod.add_component(s, 0, "AudioSource")
        assert comp["settings"]["volume"] == 1.0

    def test_multiple_non_unique_components(self):
        s = self._scene_with_go()
        comp_mod.add_component(s, 0, "BoxCollider")
        comp_mod.add_component(s, 0, "BoxCollider")  # allowed (not unique)
        assert len(comp_mod.list_components(s, 0)) == 2


class TestScripts:
    def _p(self):
        return proj_mod.create_project("ScriptTest")

    def test_create_monobehaviour(self):
        p = self._p()
        s = script_mod.create_script(p, "PlayerController")
        assert "MonoBehaviour" in s["code"]
        assert s["name"] == "PlayerController"

    def test_create_singleton(self):
        p = self._p()
        s = script_mod.create_script(p, "GameManager", template="singleton")
        assert "Instance" in s["code"]
        assert "DontDestroyOnLoad" in s["code"]

    def test_create_scriptableobject(self):
        p = self._p()
        s = script_mod.create_script(p, "ItemData", template="scriptableobject")
        assert "ScriptableObject" in s["code"]
        assert "CreateAssetMenu" in s["code"]

    def test_create_interface(self):
        p = self._p()
        s = script_mod.create_script(p, "Damageable", template="interface")
        assert "IDamageable" in s["code"]

    def test_create_enum(self):
        p = self._p()
        s = script_mod.create_script(p, "GameState", template="enum")
        assert "enum" in s["code"]

    def test_create_static(self):
        p = self._p()
        s = script_mod.create_script(p, "Utils", template="static")
        assert "static class" in s["code"]

    def test_invalid_template(self):
        p = self._p()
        with pytest.raises(ValueError):
            script_mod.create_script(p, "X", template="invalid")

    def test_empty_name(self):
        p = self._p()
        with pytest.raises(ValueError):
            script_mod.create_script(p, "")

    def test_list(self):
        p = self._p()
        script_mod.create_script(p, "A")
        script_mod.create_script(p, "B")
        assert len(script_mod.list_scripts(p)) == 2

    def test_set_code(self):
        p = self._p()
        script_mod.create_script(p, "Custom")
        script_mod.set_code(p, 0, "// my code")
        assert script_mod.get_script(p, 0)["code"] == "// my code"

    def test_remove(self):
        p = self._p()
        script_mod.create_script(p, "A")
        script_mod.create_script(p, "B")
        script_mod.remove_script(p, 0)
        assert len(script_mod.list_scripts(p)) == 1

    def test_namespace_in_code(self):
        p = self._p()
        s = script_mod.create_script(p, "X", namespace="MyGame")
        assert "MyGame" in s["code"]


class TestBuild:
    def _p(self):
        p = proj_mod.create_project("BuildTest")
        scene_mod.create_scene(p, "Main")
        return p

    def test_configure_windows(self):
        p = self._p()
        s = build_mod.configure_build(p, platform="StandaloneWindows64")
        assert s["platform"] == "StandaloneWindows64"
        assert s["mode"] == "release"

    def test_invalid_platform(self):
        p = self._p()
        with pytest.raises(ValueError):
            build_mod.configure_build(p, platform="PlayStation5")

    def test_invalid_mode(self):
        p = self._p()
        with pytest.raises(ValueError):
            build_mod.configure_build(p, mode="qa")

    def test_all_platforms(self):
        for plat in build_mod.list_build_targets():
            p = self._p()
            s = build_mod.configure_build(p, platform=plat)
            assert s["platform"] == plat

    def test_development_build(self):
        p = self._p()
        s = build_mod.configure_build(p, mode="development")
        assert s["development_build"] is True

    def test_release_not_development(self):
        p = self._p()
        s = build_mod.configure_build(p, mode="release")
        assert s["development_build"] is False

    def test_generate_command(self):
        p = self._p()
        build_mod.configure_build(p)
        result = build_mod.generate_build_command(p)
        assert "Unity" in result["command"]
        assert "batchmode" in result["command"]

    def test_output_path(self):
        p = self._p()
        s = build_mod.configure_build(p, output_path="/builds/game")
        assert s["output_path"] == "/builds/game"
