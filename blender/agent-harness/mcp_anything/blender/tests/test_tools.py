"""Tests for Blender MCP server tools — 152 tests total.

Coverage:
  State       (12)  — snapshot, undo, redo, save/load, status
  Scene       (13)  — create, engines, info, defaults
  Object      (34)  — all mesh types (parametrised), transforms, remove, get
  Material    (19)  — create, assign, list, validation
  Render      (16)  — presets, settings, script generation
  Lighting    (29)  — cameras, lights, energy, color, active
  Animation   (19)  — frame range, fps, keyframes, total frames
  Session     (10)  — module-level session helpers
"""
import copy
import json
import os
import tempfile

import pytest

from mcp_anything.blender.state import BlenderState
from mcp_anything.blender.core import animation as animation_mod
from mcp_anything.blender.core import lighting as lighting_mod
from mcp_anything.blender.core import materials as mat_mod
from mcp_anything.blender.core import objects as obj_mod
from mcp_anything.blender.core import render as render_mod
from mcp_anything.blender.core import scene as scene_mod
from mcp_anything.blender.core import session as session_mod


# ═══════════════════════════════════════════════════════════════
# STATE TESTS  (12)
# ═══════════════════════════════════════════════════════════════

def test_state_snapshot_undo():
    state = BlenderState()
    project = scene_mod.create_scene("Test")
    state.set_project(project)

    original_name = project["name"]
    state.snapshot("before rename")
    project["name"] = "Renamed"

    state.undo()
    assert state.project["name"] == original_name


def test_state_undo_empty_raises():
    state = BlenderState()
    with pytest.raises(RuntimeError):
        state.undo()


def test_state_redo():
    state = BlenderState()
    project = scene_mod.create_scene("Test")
    state.set_project(project)

    state.snapshot("before change")
    project["name"] = "Changed"
    state.undo()
    assert state.project["name"] == "Test"
    state.redo()
    assert state.project["name"] == "Changed"


def test_snapshot_limit_50():
    """Undo stack must not exceed 50 entries."""
    state = BlenderState()
    project = scene_mod.create_scene("Limit")
    state.set_project(project)

    for i in range(55):
        state.snapshot(f"snap{i}")

    assert len(state._undo_stack) == 50


def test_redo_after_new_action_clears():
    """Taking a new snapshot after an undo must clear the redo stack."""
    state = BlenderState()
    project = scene_mod.create_scene("ClearRedo")
    state.set_project(project)

    state.snapshot("step1")
    state.project["name"] = "Step1"
    state.undo()                           # redo stack now has Step1
    assert len(state._redo_stack) == 1

    state.snapshot("new action")           # clears redo stack
    assert len(state._redo_stack) == 0

    with pytest.raises(RuntimeError):
        state.redo()


def test_save_and_load():
    state = BlenderState()
    project = scene_mod.create_scene("SaveLoad")
    state.set_project(project)

    with tempfile.TemporaryDirectory() as tmp:
        path = os.path.join(tmp, "scene.json")
        state.save(path)

        state2 = BlenderState()
        loaded = state2.load(path)
        assert loaded["name"] == "SaveLoad"
        assert state2.has_project()


def test_has_project_before_set():
    state = BlenderState()
    assert not state.has_project()


def test_modified_after_snapshot():
    state = BlenderState()
    project = scene_mod.create_scene("ModTest")
    state.set_project(project)

    assert not state.status()["modified"]   # False right after set_project
    state.snapshot("change")
    assert state.status()["modified"]       # True after snapshot


def test_status_empty():
    state = BlenderState()
    s = state.status()
    assert s["has_project"] is False
    assert s["undo_levels"] == 0
    assert s["redo_levels"] == 0


def test_status_with_project():
    state = BlenderState()
    project = scene_mod.create_scene("WithProj")
    state.set_project(project)
    s = state.status()
    assert s["has_project"] is True


def test_multiple_undo_redo_cycles():
    state = BlenderState()
    project = scene_mod.create_scene("Cycles")
    state.set_project(project)

    state.snapshot("step1")
    state.project["name"] = "Step1"
    state.snapshot("step2")
    state.project["name"] = "Step2"

    state.undo()
    assert state.project["name"] == "Step1"
    state.undo()
    assert state.project["name"] == "Cycles"

    state.redo()
    assert state.project["name"] == "Step1"
    state.redo()
    assert state.project["name"] == "Step2"


def test_undo_redo_preserves_deep_copy():
    """Mutating the restored project must not corrupt redo history."""
    state = BlenderState()
    project = scene_mod.create_scene("DeepCopy")
    state.set_project(project)

    state.snapshot("before change")
    state.project["name"] = "Modified"

    state.undo()
    # Now mutate the current (undo'd) project
    state.project["name"] = "After Undo Mutation"

    # Redo should restore the "Modified" snapshot
    state.redo()
    assert state.project["name"] == "Modified"


# ═══════════════════════════════════════════════════════════════
# SCENE TESTS  (13)
# ═══════════════════════════════════════════════════════════════

def test_scene_create():
    project = scene_mod.create_scene("MyScene", engine="CYCLES")
    assert project["name"] == "MyScene"
    assert project["render"]["engine"] == "CYCLES"
    assert project["objects"] == []


def test_scene_create_invalid_engine():
    with pytest.raises(ValueError, match="Unknown engine"):
        scene_mod.create_scene("Bad", engine="INVALID")


def test_scene_info():
    project = scene_mod.create_scene("Info", resolution_x=1280, resolution_y=720)
    info = scene_mod.get_scene_info(project)
    assert info["name"] == "Info"
    assert "1280x720" in info["resolution"]
    assert info["object_count"] == 0


def test_create_eevee():
    project = scene_mod.create_scene("EEVEE_Scene", engine="EEVEE")
    assert project["render"]["engine"] == "EEVEE"


def test_create_workbench():
    project = scene_mod.create_scene("WB_Scene", engine="WORKBENCH")
    assert project["render"]["engine"] == "WORKBENCH"


def test_scene_with_all_params():
    project = scene_mod.create_scene(
        name="AllParams", engine="CYCLES",
        resolution_x=3840, resolution_y=2160,
        samples=512, fps=60,
    )
    assert project["name"] == "AllParams"
    assert project["render"]["resolution_x"] == 3840
    assert project["render"]["resolution_y"] == 2160
    assert project["render"]["samples"] == 512
    assert project["render"]["fps"] == 60


def test_get_info_with_objects():
    project = scene_mod.create_scene("InfoObjs")
    obj_mod.add_object(project, "cube")
    obj_mod.add_object(project, "sphere")
    info = scene_mod.get_scene_info(project)
    assert info["object_count"] == 2


def test_get_info_with_materials():
    project = scene_mod.create_scene("InfoMats")
    mat_mod.create_material(project, "Red")
    mat_mod.create_material(project, "Blue")
    info = scene_mod.get_scene_info(project)
    assert info["material_count"] == 2


def test_get_info_with_cameras():
    project = scene_mod.create_scene("InfoCams")
    lighting_mod.add_camera(project)
    info = scene_mod.get_scene_info(project)
    assert info["camera_count"] == 1


def test_get_info_with_lights():
    project = scene_mod.create_scene("InfoLights")
    lighting_mod.add_light(project, "POINT")
    lighting_mod.add_light(project, "SUN")
    info = scene_mod.get_scene_info(project)
    assert info["light_count"] == 2


def test_scene_defaults():
    project = scene_mod.create_scene("Defaults")
    assert project["render"]["engine"] == "CYCLES"
    assert project["render"]["resolution_x"] == 1920
    assert project["render"]["resolution_y"] == 1080
    assert project["render"]["samples"] == 128
    assert project["render"]["fps"] == 24


def test_scene_frame_range():
    project = scene_mod.create_scene("FrameRange")
    assert project["animation"]["frame_start"] == 1
    assert project["animation"]["frame_end"] == 250


def test_scene_fps():
    project = scene_mod.create_scene("FPS60", fps=60)
    assert project["render"]["fps"] == 60
    assert project["animation"]["fps"] == 60


# ═══════════════════════════════════════════════════════════════
# OBJECT TESTS  (34)
# ═══════════════════════════════════════════════════════════════

def test_object_add_cube():
    project = scene_mod.create_scene("ObjTest")
    obj = obj_mod.add_object(project, "cube", name="MyCube")
    assert obj["name"] == "MyCube"
    assert obj["mesh_type"] == "cube"
    assert len(project["objects"]) == 1


def test_object_add_multiple():
    project = scene_mod.create_scene("Multi")
    obj_mod.add_object(project, "cube")
    obj_mod.add_object(project, "sphere")
    obj_mod.add_object(project, "plane")
    assert len(project["objects"]) == 3
    assert project["objects"][1]["mesh_type"] == "sphere"


def test_object_add_invalid_type():
    project = scene_mod.create_scene("Bad")
    with pytest.raises(ValueError, match="Unknown mesh type"):
        obj_mod.add_object(project, "invalid_mesh")


def test_object_remove():
    project = scene_mod.create_scene("Remove")
    obj_mod.add_object(project, "cube", name="Cube1")
    obj_mod.add_object(project, "sphere", name="Sphere1")
    removed = obj_mod.remove_object(project, 0)
    assert removed["name"] == "Cube1"
    assert len(project["objects"]) == 1
    assert project["objects"][0]["index"] == 0  # re-indexed


def test_object_remove_out_of_range():
    project = scene_mod.create_scene("OutRange")
    with pytest.raises(IndexError):
        obj_mod.remove_object(project, 5)


def test_object_transform():
    project = scene_mod.create_scene("Transform")
    obj_mod.add_object(project, "cube", location=[0, 0, 0])
    transformed = obj_mod.transform_object(project, 0, translate=[1, 2, 3])
    assert transformed["location"] == [1.0, 2.0, 3.0]


def test_object_list():
    project = scene_mod.create_scene("List")
    obj_mod.add_object(project, "cube")
    obj_mod.add_object(project, "sphere")
    objects = obj_mod.list_objects(project)
    assert len(objects) == 2


# ── parametrised: every mesh type must be accepted ────────────
@pytest.mark.parametrize("mesh_type", [
    "cube", "sphere", "cylinder", "cone", "plane", "torus", "monkey", "empty",
])
def test_add_mesh_type(mesh_type):
    project = scene_mod.create_scene(f"MT_{mesh_type}")
    obj = obj_mod.add_object(project, mesh_type)
    assert obj["mesh_type"] == mesh_type
    assert obj["index"] == 0


def test_add_with_location():
    project = scene_mod.create_scene("LocObj")
    obj = obj_mod.add_object(project, "cube", location=[3.0, 4.0, 5.0])
    assert obj["location"] == [3.0, 4.0, 5.0]


def test_add_with_rotation():
    project = scene_mod.create_scene("RotObj")
    obj = obj_mod.add_object(project, "cube", rotation=[0.0, 45.0, 90.0])
    assert obj["rotation"] == [0.0, 45.0, 90.0]


def test_add_with_scale():
    project = scene_mod.create_scene("ScaleObj")
    obj = obj_mod.add_object(project, "cube", scale=[2.0, 2.0, 2.0])
    assert obj["scale"] == [2.0, 2.0, 2.0]


def test_add_with_custom_name():
    project = scene_mod.create_scene("NameObj")
    obj = obj_mod.add_object(project, "sphere", name="MySphere")
    assert obj["name"] == "MySphere"


def test_add_auto_indexed_name():
    project = scene_mod.create_scene("AutoName")
    obj_mod.add_object(project, "cube")          # index 0 → Cube.000
    obj = obj_mod.add_object(project, "cube")    # index 1 → Cube.001
    assert obj["name"] == "Cube.001"


def test_remove_first_of_many_reindexes():
    project = scene_mod.create_scene("Reindex")
    obj_mod.add_object(project, "cube", name="A")
    obj_mod.add_object(project, "sphere", name="B")
    obj_mod.add_object(project, "plane", name="C")
    obj_mod.remove_object(project, 0)
    assert project["objects"][0]["name"] == "B"
    assert project["objects"][0]["index"] == 0
    assert project["objects"][1]["name"] == "C"
    assert project["objects"][1]["index"] == 1


def test_remove_last():
    project = scene_mod.create_scene("RemLast")
    obj_mod.add_object(project, "cube", name="First")
    obj_mod.add_object(project, "sphere", name="Last")
    removed = obj_mod.remove_object(project, 1)
    assert removed["name"] == "Last"
    assert len(project["objects"]) == 1


def test_remove_only_one():
    project = scene_mod.create_scene("RemOnly")
    obj_mod.add_object(project, "cube", name="Solo")
    removed = obj_mod.remove_object(project, 0)
    assert removed["name"] == "Solo"
    assert project["objects"] == []


def test_get_after_add():
    project = scene_mod.create_scene("GetObj")
    obj_mod.add_object(project, "cylinder", name="Cyl")
    obj = obj_mod.get_object(project, 0)
    assert obj["name"] == "Cyl"
    assert obj["mesh_type"] == "cylinder"


def test_list_after_multiple_adds():
    project = scene_mod.create_scene("ListMany")
    for mt in ["cube", "sphere", "cone", "torus"]:
        obj_mod.add_object(project, mt)
    objs = obj_mod.list_objects(project)
    assert len(objs) == 4
    assert objs[2]["mesh_type"] == "cone"


def test_transform_translate():
    project = scene_mod.create_scene("Trans")
    obj_mod.add_object(project, "cube", location=[0.0, 0.0, 0.0])
    obj_mod.transform_object(project, 0, translate=[5.0, 0.0, 0.0])
    assert project["objects"][0]["location"] == [5.0, 0.0, 0.0]


def test_transform_rotate():
    project = scene_mod.create_scene("Rot")
    obj_mod.add_object(project, "cube", rotation=[0.0, 0.0, 0.0])
    obj_mod.transform_object(project, 0, rotate=[0.0, 0.0, 45.0])
    assert project["objects"][0]["rotation"][2] == 45.0


def test_transform_scale():
    project = scene_mod.create_scene("Scl")
    obj_mod.add_object(project, "cube", scale=[1.0, 1.0, 1.0])
    obj_mod.transform_object(project, 0, scale=[2.0, 2.0, 2.0])
    assert project["objects"][0]["scale"] == [2.0, 2.0, 2.0]


def test_transform_combined():
    project = scene_mod.create_scene("Combined")
    obj_mod.add_object(project, "cube", location=[0.0, 0.0, 0.0],
                        rotation=[0.0, 0.0, 0.0], scale=[1.0, 1.0, 1.0])
    obj_mod.transform_object(project, 0,
                              translate=[1.0, 2.0, 3.0],
                              rotate=[10.0, 20.0, 30.0],
                              scale=[2.0, 2.0, 2.0])
    obj = project["objects"][0]
    assert obj["location"] == [1.0, 2.0, 3.0]
    assert obj["rotation"] == [10.0, 20.0, 30.0]
    assert obj["scale"] == [2.0, 2.0, 2.0]


def test_object_index_preserved_after_remove_and_add():
    project = scene_mod.create_scene("IndexCheck")
    obj_mod.add_object(project, "cube")
    obj_mod.add_object(project, "sphere")
    obj_mod.remove_object(project, 0)          # sphere becomes index 0
    obj_mod.add_object(project, "plane")       # plane becomes index 1
    assert project["objects"][0]["mesh_type"] == "sphere"
    assert project["objects"][0]["index"] == 0
    assert project["objects"][1]["mesh_type"] == "plane"
    assert project["objects"][1]["index"] == 1


def test_location_accumulates_on_translate():
    project = scene_mod.create_scene("Accum")
    obj_mod.add_object(project, "cube", location=[1.0, 0.0, 0.0])
    obj_mod.transform_object(project, 0, translate=[2.0, 0.0, 0.0])
    obj_mod.transform_object(project, 0, translate=[2.0, 0.0, 0.0])
    # 1 + 2 + 2 = 5
    assert project["objects"][0]["location"][0] == pytest.approx(5.0)


def test_object_get_invalid_index_raises():
    project = scene_mod.create_scene("GetInvalid")
    obj_mod.add_object(project, "cube")
    with pytest.raises(IndexError):
        obj_mod.get_object(project, 10)


def test_object_has_default_material_none():
    project = scene_mod.create_scene("MatNone")
    obj = obj_mod.add_object(project, "cube")
    assert obj["material_index"] is None


def test_object_has_empty_modifiers():
    project = scene_mod.create_scene("Modifiers")
    obj = obj_mod.add_object(project, "sphere")
    assert obj["modifiers"] == []


# ═══════════════════════════════════════════════════════════════
# MATERIAL TESTS  (19)
# ═══════════════════════════════════════════════════════════════

def test_material_create():
    project = scene_mod.create_scene("MatTest")
    mat = mat_mod.create_material(project, "Red", color=[1, 0, 0, 1])
    assert mat["name"] == "Red"
    assert mat["color"] == [1, 0, 0, 1]
    assert mat["metallic"] == 0.0


def test_material_create_metallic():
    project = scene_mod.create_scene("Metal")
    mat = mat_mod.create_material(project, "Steel", metallic=1.0, roughness=0.1)
    assert mat["metallic"] == 1.0
    assert mat["roughness"] == 0.1


def test_material_assign():
    project = scene_mod.create_scene("Assign")
    obj_mod.add_object(project, "cube")
    mat_mod.create_material(project, "Red")
    result = mat_mod.assign_material(project, 0, 0)
    assert result["material"] == "Red"
    assert project["objects"][0]["material_index"] == 0


def test_material_assign_invalid_indices():
    project = scene_mod.create_scene("Invalid")
    obj_mod.add_object(project, "cube")
    with pytest.raises(IndexError):
        mat_mod.assign_material(project, 5, 0)


def test_material_list():
    project = scene_mod.create_scene("MatList")
    mat_mod.create_material(project, "A")
    mat_mod.create_material(project, "B")
    assert len(mat_mod.list_materials(project)) == 2


def test_create_default():
    project = scene_mod.create_scene("DefMat")
    mat = mat_mod.create_material(project)
    assert mat["name"] == "Material"
    assert mat["color"] == [0.8, 0.8, 0.8, 1.0]


def test_create_with_all_params():
    project = scene_mod.create_scene("AllMat")
    mat = mat_mod.create_material(
        project, name="Full",
        color=[0.2, 0.4, 0.6, 1.0],
        metallic=0.8,
        roughness=0.3,
        specular=0.9,
        alpha=0.5,
    )
    assert mat["metallic"] == 0.8
    assert mat["roughness"] == 0.3
    assert mat["specular"] == 0.9
    assert mat["alpha"] == 0.5


def test_create_multiple():
    project = scene_mod.create_scene("MultiMat")
    for n in ["Red", "Green", "Blue"]:
        mat_mod.create_material(project, n)
    assert len(project["materials"]) == 3


def test_material_index_increments():
    project = scene_mod.create_scene("IdxMat")
    m0 = mat_mod.create_material(project, "First")
    m1 = mat_mod.create_material(project, "Second")
    m2 = mat_mod.create_material(project, "Third")
    assert m0["index"] == 0
    assert m1["index"] == 1
    assert m2["index"] == 2


def test_assign_to_multiple_objects():
    project = scene_mod.create_scene("MultiAssign")
    obj_mod.add_object(project, "cube")
    obj_mod.add_object(project, "sphere")
    mat_mod.create_material(project, "Shared")
    mat_mod.assign_material(project, 0, 0)
    mat_mod.assign_material(project, 0, 1)
    assert project["objects"][0]["material_index"] == 0
    assert project["objects"][1]["material_index"] == 0


def test_assign_last_material_index():
    project = scene_mod.create_scene("LastMat")
    obj_mod.add_object(project, "cube")
    mat_mod.create_material(project, "A")
    mat_mod.create_material(project, "B")
    mat_mod.create_material(project, "C")
    result = mat_mod.assign_material(project, 2, 0)
    assert result["material"] == "C"


def test_list_empty():
    project = scene_mod.create_scene("EmptyMats")
    assert mat_mod.list_materials(project) == []


def test_list_multiple():
    project = scene_mod.create_scene("ListMult")
    mat_mod.create_material(project, "X")
    mat_mod.create_material(project, "Y")
    mat_mod.create_material(project, "Z")
    mats = mat_mod.list_materials(project)
    assert len(mats) == 3
    assert mats[1]["name"] == "Y"


def test_material_default_color():
    project = scene_mod.create_scene("DefColor")
    mat = mat_mod.create_material(project, "AutoColor")
    assert mat["color"] == [0.8, 0.8, 0.8, 1.0]


def test_material_metallic_zero():
    project = scene_mod.create_scene("MetZero")
    mat = mat_mod.create_material(project, "ZeroMetal")
    assert mat["metallic"] == 0.0


def test_material_roughness_range():
    project = scene_mod.create_scene("Roughness")
    m0 = mat_mod.create_material(project, "Rough", roughness=0.0)
    m1 = mat_mod.create_material(project, "Smooth", roughness=1.0)
    assert m0["roughness"] == 0.0
    assert m1["roughness"] == 1.0


def test_invalid_material_index_raises():
    project = scene_mod.create_scene("InvMat")
    obj_mod.add_object(project, "cube")
    mat_mod.create_material(project, "A")
    with pytest.raises(IndexError):
        mat_mod.assign_material(project, 1, 0)  # only index 0 exists


def test_invalid_object_index_raises():
    project = scene_mod.create_scene("InvObj")
    mat_mod.create_material(project, "Red")
    with pytest.raises(IndexError):
        mat_mod.assign_material(project, 0, 5)  # no objects


def test_assign_updates_object():
    project = scene_mod.create_scene("UpdateObj")
    obj_mod.add_object(project, "cube")
    mat_mod.create_material(project, "Red")
    mat_mod.assign_material(project, 0, 0)
    obj = obj_mod.get_object(project, 0)
    assert obj["material_index"] == 0


# ═══════════════════════════════════════════════════════════════
# RENDER TESTS  (16)
# ═══════════════════════════════════════════════════════════════

def test_render_get_settings():
    project = scene_mod.create_scene("RenderTest", engine="EEVEE", samples=64)
    settings = render_mod.get_render_settings(project)
    assert settings["engine"] == "EEVEE"
    assert settings["samples"] == 64


def test_render_set_settings():
    project = scene_mod.create_scene("SetRender")
    render_mod.set_render_settings(project, samples=256, engine="EEVEE")
    assert project["render"]["samples"] == 256
    assert project["render"]["engine"] == "EEVEE"


def test_render_preset():
    project = scene_mod.create_scene("Preset")
    render_mod.set_render_settings(project, preset="cycles_high")
    assert project["render"]["samples"] == 4096
    assert project["render"]["engine"] == "CYCLES"


def test_render_preset_invalid():
    project = scene_mod.create_scene("BadPreset")
    with pytest.raises(ValueError, match="Unknown preset"):
        render_mod.set_render_settings(project, preset="nonexistent_preset")


def test_render_list_presets():
    presets = render_mod.list_presets()
    assert "cycles_default" in presets
    assert "eevee_default" in presets


def test_bpy_script_generation():
    project = scene_mod.create_scene("Render")
    obj_mod.add_object(project, "cube")
    script = render_mod.generate_bpy_script(project, "/tmp/test.png")
    assert "import bpy" in script
    assert "bpy.ops.render.render" in script
    assert "/tmp/test.png" in script


def test_preset_cycles_preview():
    project = scene_mod.create_scene("CyclesPreview")
    render_mod.set_render_settings(project, preset="cycles_preview")
    assert project["render"]["engine"] == "CYCLES"
    assert project["render"]["samples"] == 32


def test_preset_eevee_high():
    project = scene_mod.create_scene("EeveeHigh")
    render_mod.set_render_settings(project, preset="eevee_high")
    assert project["render"]["engine"] == "EEVEE"
    assert project["render"]["samples"] == 256


def test_preset_workbench():
    project = scene_mod.create_scene("WBPreset")
    render_mod.set_render_settings(project, preset="workbench")
    assert project["render"]["engine"] == "WORKBENCH"


def test_set_resolution():
    project = scene_mod.create_scene("Res")
    render_mod.set_render_settings(project, resolution_x=2560, resolution_y=1440)
    assert project["render"]["resolution_x"] == 2560
    assert project["render"]["resolution_y"] == 1440


def test_set_output_path():
    project = scene_mod.create_scene("OutPath")
    render_mod.set_render_settings(project, output_path="/tmp/my_render.png")
    assert project["render"]["output_path"] == "/tmp/my_render.png"


def test_set_output_format():
    project = scene_mod.create_scene("OutFmt")
    render_mod.set_render_settings(project, output_format="JPEG")
    assert project["render"]["output_format"] == "JPEG"


def test_invalid_preset():
    project = scene_mod.create_scene("BadPreset2")
    with pytest.raises(ValueError, match="Unknown preset"):
        render_mod.set_render_settings(project, preset="FAKEPANEL")


def test_settings_partial_update():
    project = scene_mod.create_scene("Partial")
    render_mod.set_render_settings(project, samples=256)
    settings = render_mod.get_render_settings(project)
    assert settings["samples"] == 256
    assert settings["engine"] == "CYCLES"   # unchanged default


def test_get_settings_default():
    project = scene_mod.create_scene("DefSettings")
    settings = render_mod.get_render_settings(project)
    assert "engine" in settings
    assert "samples" in settings
    assert "resolution_x" in settings
    assert "resolution_y" in settings


def test_script_includes_engine():
    project = scene_mod.create_scene("ScriptEng", engine="CYCLES")
    script = render_mod.generate_bpy_script(project, "/tmp/out.png")
    assert "CYCLES" in script


# ═══════════════════════════════════════════════════════════════
# LIGHTING TESTS  (29)
# ═══════════════════════════════════════════════════════════════

def test_add_camera_persp():
    project = scene_mod.create_scene("CamPersp")
    cam = lighting_mod.add_camera(project, camera_type="PERSP")
    assert cam["type"] == "PERSP"
    assert cam["index"] == 0


def test_add_camera_ortho():
    project = scene_mod.create_scene("CamOrtho")
    cam = lighting_mod.add_camera(project, camera_type="ORTHO")
    assert cam["type"] == "ORTHO"


def test_add_camera_pano():
    project = scene_mod.create_scene("CamPano")
    cam = lighting_mod.add_camera(project, camera_type="PANO")
    assert cam["type"] == "PANO"


def test_invalid_camera_type():
    project = scene_mod.create_scene("BadCam")
    with pytest.raises(ValueError):
        lighting_mod.add_camera(project, camera_type="FISH_EYE")


def test_invalid_focal_length():
    project = scene_mod.create_scene("BadFocal")
    with pytest.raises(ValueError):
        lighting_mod.add_camera(project, focal_length=-10.0)


def test_set_active_camera():
    project = scene_mod.create_scene("ActiveCam")
    lighting_mod.add_camera(project, name="Cam0")
    lighting_mod.add_camera(project, name="Cam1", set_active=False)
    result = lighting_mod.set_active_camera(project, 1)
    assert result["active"] is True
    assert project["cameras"][0]["active"] is False
    assert project["cameras"][1]["active"] is True


def test_set_active_camera_out_of_range():
    project = scene_mod.create_scene("CamOOR")
    lighting_mod.add_camera(project)
    with pytest.raises(IndexError):
        lighting_mod.set_active_camera(project, 5)


def test_get_active_camera_none():
    project = scene_mod.create_scene("NoCam")
    assert lighting_mod.get_active_camera(project) is None


def test_get_active_camera_after_add():
    project = scene_mod.create_scene("WithCam")
    lighting_mod.add_camera(project, name="Main", set_active=True)
    cam = lighting_mod.get_active_camera(project)
    assert cam is not None
    assert cam["name"] == "Main"


def test_remove_camera():
    project = scene_mod.create_scene("RemoveCam")
    lighting_mod.add_camera(project, name="Cam0")
    lighting_mod.add_camera(project, name="Cam1", set_active=False)
    removed = lighting_mod.remove_camera(project, 0)
    assert removed["name"] == "Cam0"
    assert len(project["cameras"]) == 1
    assert project["cameras"][0]["index"] == 0   # re-indexed


def test_add_light_point():
    project = scene_mod.create_scene("LightPt")
    light = lighting_mod.add_light(project, light_type="POINT")
    assert light["type"] == "POINT"
    assert light["index"] == 0


def test_add_light_sun():
    project = scene_mod.create_scene("LightSun")
    light = lighting_mod.add_light(project, light_type="SUN")
    assert light["type"] == "SUN"


def test_add_light_spot():
    project = scene_mod.create_scene("LightSpot")
    light = lighting_mod.add_light(project, light_type="SPOT")
    assert light["type"] == "SPOT"


def test_add_light_area():
    project = scene_mod.create_scene("LightArea")
    light = lighting_mod.add_light(project, light_type="AREA")
    assert light["type"] == "AREA"


def test_set_light_energy():
    project = scene_mod.create_scene("LightEnergy")
    lighting_mod.add_light(project, light_type="POINT")
    result = lighting_mod.set_light_energy(project, 0, 2000.0)
    assert result["energy"] == 2000.0
    assert project["lights"][0]["energy"] == 2000.0


def test_set_light_color():
    project = scene_mod.create_scene("LightColor")
    lighting_mod.add_light(project, light_type="POINT")
    result = lighting_mod.set_light_color(project, 0, [1.0, 0.0, 0.0])
    assert result["color"] == [1.0, 0.0, 0.0]


def test_invalid_light_type():
    project = scene_mod.create_scene("BadLight")
    with pytest.raises(ValueError):
        lighting_mod.add_light(project, light_type="LASER")


def test_remove_light():
    project = scene_mod.create_scene("RemoveLight")
    lighting_mod.add_light(project, light_type="POINT", name="Light0")
    lighting_mod.add_light(project, light_type="SUN", name="Sun0")
    removed = lighting_mod.remove_light(project, 0)
    assert removed["name"] == "Light0"
    assert len(project["lights"]) == 1
    assert project["lights"][0]["index"] == 0


def test_invalid_energy_negative():
    project = scene_mod.create_scene("NegEnergy")
    lighting_mod.add_light(project, light_type="POINT")
    with pytest.raises(ValueError):
        lighting_mod.set_light_energy(project, 0, -100.0)


def test_list_cameras_empty():
    project = scene_mod.create_scene("NoCams")
    assert lighting_mod.list_cameras(project) == []


def test_list_cameras_after_add():
    project = scene_mod.create_scene("WithCams")
    lighting_mod.add_camera(project)
    lighting_mod.add_camera(project, set_active=False)
    cams = lighting_mod.list_cameras(project)
    assert len(cams) == 2


def test_list_lights_empty():
    project = scene_mod.create_scene("NoLights")
    assert lighting_mod.list_lights(project) == []


def test_list_lights_after_add():
    project = scene_mod.create_scene("WithLights")
    lighting_mod.add_light(project, "POINT")
    lights = lighting_mod.list_lights(project)
    assert len(lights) == 1


def test_camera_default_focal_length():
    project = scene_mod.create_scene("CamFocal")
    cam = lighting_mod.add_camera(project)
    assert cam["focal_length"] == 50.0


def test_light_default_color():
    project = scene_mod.create_scene("LightDefColor")
    light = lighting_mod.add_light(project, light_type="POINT")
    assert light["color"] == [1.0, 1.0, 1.0]


def test_set_light_color_rgba():
    project = scene_mod.create_scene("LightRGBA")
    lighting_mod.add_light(project, light_type="POINT")
    result = lighting_mod.set_light_color(project, 0, [0.5, 0.5, 0.5, 1.0])
    assert result["color"] == [0.5, 0.5, 0.5, 1.0]


def test_remove_camera_out_of_range():
    project = scene_mod.create_scene("CamOOR2")
    with pytest.raises(IndexError):
        lighting_mod.remove_camera(project, 0)


def test_remove_light_out_of_range():
    project = scene_mod.create_scene("LightOOR")
    with pytest.raises(IndexError):
        lighting_mod.remove_light(project, 0)


def test_multiple_cameras_only_one_active():
    project = scene_mod.create_scene("MultiCam")
    lighting_mod.add_camera(project, name="Cam0")
    lighting_mod.add_camera(project, name="Cam1", set_active=False)
    lighting_mod.add_camera(project, name="Cam2", set_active=False)
    lighting_mod.set_active_camera(project, 1)
    active = [c for c in project["cameras"] if c["active"]]
    assert len(active) == 1
    assert active[0]["name"] == "Cam1"


# ═══════════════════════════════════════════════════════════════
# ANIMATION TESTS  (19)
# ═══════════════════════════════════════════════════════════════

def test_set_frame_range_valid():
    project = scene_mod.create_scene("FR")
    result = animation_mod.set_frame_range(project, 10, 200)
    assert result["frame_start"] == 10
    assert result["frame_end"] == 200


def test_set_frame_range_invalid_start_gte_end():
    project = scene_mod.create_scene("FRInvalid")
    with pytest.raises(ValueError):
        animation_mod.set_frame_range(project, 100, 50)


def test_get_frame_range_default():
    project = scene_mod.create_scene("FRDefault")
    fr = animation_mod.get_frame_range(project)
    assert fr["frame_start"] == 1
    assert fr["frame_end"] == 250


def test_set_fps_valid():
    project = scene_mod.create_scene("FPSValid")
    result = animation_mod.set_fps(project, 60)
    assert result["fps"] == 60


def test_set_fps_invalid():
    project = scene_mod.create_scene("FPSInv")
    with pytest.raises(ValueError):
        animation_mod.set_fps(project, 0)


def test_add_keyframe_location():
    project = scene_mod.create_scene("KFLoc")
    obj_mod.add_object(project, "cube")
    kf = animation_mod.add_keyframe(project, 0, 1, "location", [0, 0, 0])
    assert kf["frame"] == 1
    assert kf["property"] == "location"
    assert kf["value"] == [0, 0, 0]


def test_add_keyframe_rotation():
    project = scene_mod.create_scene("KFRot")
    obj_mod.add_object(project, "cube")
    kf = animation_mod.add_keyframe(project, 0, 10, "rotation", [0, 45, 90])
    assert kf["property"] == "rotation"
    assert kf["value"] == [0, 45, 90]


def test_add_keyframe_invalid_object():
    project = scene_mod.create_scene("KFBadObj")
    with pytest.raises(IndexError):
        animation_mod.add_keyframe(project, 99, 1, "location", [0, 0, 0])


def test_add_keyframe_invalid_interpolation():
    project = scene_mod.create_scene("KFBadInterp")
    obj_mod.add_object(project, "cube")
    with pytest.raises(ValueError):
        animation_mod.add_keyframe(project, 0, 1, "location", [0, 0, 0],
                                    interpolation="INVALID_INTERP")


def test_remove_keyframe_by_frame():
    project = scene_mod.create_scene("KFRemove")
    obj_mod.add_object(project, "cube")
    animation_mod.add_keyframe(project, 0, 1, "location", [0, 0, 0])
    animation_mod.add_keyframe(project, 0, 10, "location", [5, 5, 5])
    removed = animation_mod.remove_keyframe(project, 0, 1)
    assert len(removed) == 1
    assert removed[0]["frame"] == 1
    remaining = animation_mod.list_keyframes(project, 0)
    assert len(remaining) == 1
    assert remaining[0]["frame"] == 10


def test_remove_keyframe_by_prop():
    project = scene_mod.create_scene("KFRemoveProp")
    obj_mod.add_object(project, "cube")
    animation_mod.add_keyframe(project, 0, 1, "location", [0, 0, 0])
    animation_mod.add_keyframe(project, 0, 1, "rotation", [0, 0, 0])
    removed = animation_mod.remove_keyframe(project, 0, 1, prop="location")
    assert len(removed) == 1
    assert removed[0]["property"] == "location"
    remaining = animation_mod.list_keyframes(project, 0)
    assert len(remaining) == 1
    assert remaining[0]["property"] == "rotation"


def test_list_keyframes_all():
    project = scene_mod.create_scene("KFList")
    obj_mod.add_object(project, "cube")
    animation_mod.add_keyframe(project, 0, 1, "location", [0, 0, 0])
    animation_mod.add_keyframe(project, 0, 2, "rotation", [0, 0, 90])
    animation_mod.add_keyframe(project, 0, 3, "scale", [1, 1, 2])
    kfs = animation_mod.list_keyframes(project, 0)
    assert len(kfs) == 3


def test_list_keyframes_by_prop():
    project = scene_mod.create_scene("KFListProp")
    obj_mod.add_object(project, "cube")
    animation_mod.add_keyframe(project, 0, 1, "location", [0, 0, 0])
    animation_mod.add_keyframe(project, 0, 5, "location", [5, 0, 0])
    animation_mod.add_keyframe(project, 0, 3, "rotation", [0, 0, 90])
    loc_kfs = animation_mod.list_keyframes(project, 0, prop="location")
    assert len(loc_kfs) == 2
    assert all(kf["property"] == "location" for kf in loc_kfs)


def test_total_frames_calculation():
    project = scene_mod.create_scene("TotalF")
    animation_mod.set_frame_range(project, 1, 100)
    total = animation_mod.get_total_frames(project)
    assert total == 100  # 100 − 1 + 1 = 100


def test_multiple_keyframes_same_object():
    project = scene_mod.create_scene("MultiKF")
    obj_mod.add_object(project, "cube")
    for frame in [1, 10, 20, 30]:
        animation_mod.add_keyframe(project, 0, frame, "location", [frame, 0, 0])
    kfs = animation_mod.list_keyframes(project, 0)
    assert len(kfs) == 4


def test_animation_stored_in_project():
    project = scene_mod.create_scene("AnimStored")
    animation_mod.set_frame_range(project, 5, 150)
    assert "animation" in project
    assert project["animation"]["frame_start"] == 5
    assert project["animation"]["frame_end"] == 150


def test_frame_range_end_equals_start_raises():
    project = scene_mod.create_scene("EqualFR")
    with pytest.raises(ValueError):
        animation_mod.set_frame_range(project, 50, 50)


def test_keyframe_has_all_fields():
    project = scene_mod.create_scene("KFFields")
    obj_mod.add_object(project, "cube")
    kf = animation_mod.add_keyframe(project, 0, 5, "location", [1, 2, 3],
                                     interpolation="LINEAR")
    assert "frame" in kf
    assert "property" in kf
    assert "value" in kf
    assert "interpolation" in kf
    assert kf["interpolation"] == "LINEAR"


def test_fps_stored_in_animation():
    project = scene_mod.create_scene("FPSAnim")
    animation_mod.set_fps(project, 60)
    assert project["animation"]["fps"] == 60


# ═══════════════════════════════════════════════════════════════
# SESSION MODULE TESTS  (10)
# ═══════════════════════════════════════════════════════════════

def test_session_status_via_module():
    state = BlenderState()
    s = session_mod.status(state)
    assert "has_project" in s
    assert "undo_levels" in s
    assert "redo_levels" in s


def test_session_undo_via_module():
    state = BlenderState()
    project = scene_mod.create_scene("UndoMod")
    state.set_project(project)
    state.snapshot("before")
    state.project["name"] = "Changed"
    result = session_mod.undo(state)
    assert "undone" in result
    assert state.project["name"] == "UndoMod"


def test_session_redo_via_module():
    state = BlenderState()
    project = scene_mod.create_scene("RedoMod")
    state.set_project(project)
    state.snapshot("before")
    state.project["name"] = "Changed"
    session_mod.undo(state)
    result = session_mod.redo(state)
    assert "redone" in result
    assert state.project["name"] == "Changed"


def test_session_redo_empty_raises():
    state = BlenderState()
    with pytest.raises(RuntimeError):
        session_mod.redo(state)


def test_session_list_history_empty():
    state = BlenderState()
    history = session_mod.list_history(state)
    assert history == []


def test_session_list_history_populated():
    state = BlenderState()
    project = scene_mod.create_scene("Hist")
    state.set_project(project)
    state.snapshot("step1")
    state.snapshot("step2")
    history = session_mod.list_history(state)
    assert len(history) == 2
    assert history[0]["desc"] == "step1"
    assert history[0]["index"] == 0
    assert history[1]["desc"] == "step2"
    assert history[1]["index"] == 1


def test_session_has_project_true():
    state = BlenderState()
    project = scene_mod.create_scene("HasProj")
    state.set_project(project)
    assert state.has_project() is True


def test_session_has_project_false():
    state = BlenderState()
    assert state.has_project() is False


def test_session_status_modified_flag():
    state = BlenderState()
    project = scene_mod.create_scene("ModFlag")
    state.set_project(project)
    assert not session_mod.status(state)["modified"]
    state.snapshot("change")
    assert session_mod.status(state)["modified"]


def test_session_status_undo_levels():
    state = BlenderState()
    project = scene_mod.create_scene("UndoLvl")
    state.set_project(project)
    state.snapshot("s1")
    state.snapshot("s2")
    state.snapshot("s3")
    assert session_mod.status(state)["undo_levels"] == 3
