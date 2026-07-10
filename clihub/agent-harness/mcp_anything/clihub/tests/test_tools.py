"""Tests for CLI-Hub MCP server — 90+ tests total.

Coverage:
  Registry        (28)  — list, search, get_cli_info, categories, filter, stats, cache
  Installer       (18)  — is_installed, install_cli, uninstall_cli, list_installed
  Runner          (20)  — get_entry_point, run_command, get_help, get_command_help
  Session         (16)  — create, send, info, close, list, errors
  State           (10)  — CLIHubState registry cache, sessions, status

All tests run offline with mocking — no network or real CLI tools required.
"""
import json
import subprocess
import time
from typing import Optional
from unittest.mock import MagicMock, patch

import pytest

from mcp_anything.clihub.core import registry as reg_mod
from mcp_anything.clihub.core import installer as inst_mod
from mcp_anything.clihub.core import runner as runner_mod
from mcp_anything.clihub.core import session as sess_mod
from mcp_anything.clihub.state import CLIHubState


# ══════════════════════════════════════════════════════════════════
# FIXTURES
# ══════════════════════════════════════════════════════════════════

SAMPLE_REGISTRY = {
    "meta": {"updated": "2024-01-01"},
    "clis": [
        {
            "name": "blender",
            "display_name": "Blender",
            "description": "3D creation suite for modeling, rigging, animation, and rendering",
            "category": "3d",
            "install_cmd": "pip install cli-anything-blender",
            "entry_point": "cli-anything-blender",
            "version": "1.0.0",
        },
        {
            "name": "gimp",
            "display_name": "GIMP",
            "description": "GNU Image Manipulation Program for photo editing",
            "category": "image",
            "install_cmd": "pip install cli-anything-gimp",
            "entry_point": "cli-anything-gimp",
            "version": "1.0.0",
        },
        {
            "name": "audacity",
            "display_name": "Audacity",
            "description": "Multi-track audio editor and recorder",
            "category": "audio",
            "install_cmd": "pip install cli-anything-audacity",
            "entry_point": "cli-anything-audacity",
            "version": "1.0.0",
        },
        {
            "name": "inkscape",
            "display_name": "Inkscape",
            "description": "Professional vector graphics editor",
            "category": "image",
            "install_cmd": "pip install cli-anything-inkscape",
            "entry_point": "cli-anything-inkscape",
            "version": "1.0.0",
        },
        {
            "name": "ollama",
            "display_name": "Ollama",
            "description": "Run large language models locally",
            "category": "ai",
            "install_cmd": "pip install cli-anything-ollama",
            "entry_point": "cli-anything-ollama",
            "version": "1.0.0",
        },
        {
            "name": "libreoffice",
            "display_name": "LibreOffice",
            "description": "Open source office suite for documents, spreadsheets, presentations",
            "category": "office",
            "install_cmd": "pip install cli-anything-libreoffice",
            "entry_point": "cli-anything-libreoffice",
            "version": "1.0.0",
        },
        {
            "name": "kdenlive",
            "display_name": "Kdenlive",
            "description": "Non-linear video editor",
            "category": "video",
            "install_cmd": "pip install cli-anything-kdenlive",
            "entry_point": "cli-anything-kdenlive",
            "version": "1.0.0",
        },
        {
            "name": "freecad",
            "display_name": "FreeCAD",
            "description": "Parametric 3D CAD modeler",
            "category": "3d",
            "install_cmd": "pip install cli-anything-freecad",
            "entry_point": "cli-anything-freecad",
            "version": "1.0.0",
        },
        {
            "name": "comfyui",
            "display_name": "ComfyUI",
            "description": "Stable Diffusion GUI and inference server",
            "category": "ai",
            "install_cmd": "pip install cli-anything-comfyui",
            "entry_point": "cli-anything-comfyui",
            "version": "1.0.0",
        },
        {
            "name": "obs",
            "display_name": "OBS Studio",
            "description": "Open source software for video recording and live streaming",
            "category": "video",
            "install_cmd": "pip install cli-anything-obs",
            "entry_point": "cli-anything-obs",
            "version": "1.0.0",
        },
    ],
}


@pytest.fixture(autouse=True)
def patch_registry(monkeypatch):
    """Patch all registry network calls to use SAMPLE_REGISTRY."""
    monkeypatch.setattr(reg_mod, "fetch_registry", lambda refresh=False: SAMPLE_REGISTRY)


@pytest.fixture(autouse=True)
def clear_sessions():
    """Clear session state between tests."""
    sess_mod.clear_sessions()
    yield
    sess_mod.clear_sessions()


# ══════════════════════════════════════════════════════════════════
# REGISTRY TESTS  (28)
# ══════════════════════════════════════════════════════════════════


class TestRegistryListClis:
    def test_list_clis_returns_list(self):
        result = reg_mod.list_clis()
        assert isinstance(result, list)

    def test_list_clis_not_empty(self):
        result = reg_mod.list_clis()
        assert len(result) > 0

    def test_list_clis_count_matches_fixture(self):
        result = reg_mod.list_clis()
        assert len(result) == 10

    def test_list_clis_each_has_name(self):
        for cli in reg_mod.list_clis():
            assert "name" in cli

    def test_list_clis_each_has_description(self):
        for cli in reg_mod.list_clis():
            assert "description" in cli

    def test_list_clis_each_has_category(self):
        for cli in reg_mod.list_clis():
            assert "category" in cli

    def test_list_clis_each_has_install_cmd(self):
        for cli in reg_mod.list_clis():
            assert "install_cmd" in cli

    def test_list_clis_each_has_entry_point(self):
        for cli in reg_mod.list_clis():
            assert "entry_point" in cli


class TestRegistrySearch:
    def test_search_by_name(self):
        results = reg_mod.search_clis("blender")
        assert any(c["name"] == "blender" for c in results)

    def test_search_by_description(self):
        results = reg_mod.search_clis("image manipulation")
        assert any(c["name"] == "gimp" for c in results)

    def test_search_by_category(self):
        results = reg_mod.search_clis("audio")
        assert any(c["name"] == "audacity" for c in results)

    def test_search_by_display_name(self):
        results = reg_mod.search_clis("GNU Image")
        assert any(c["name"] == "gimp" for c in results)

    def test_search_case_insensitive(self):
        results = reg_mod.search_clis("BLENDER")
        assert any(c["name"] == "blender" for c in results)

    def test_search_no_results(self):
        results = reg_mod.search_clis("xyzzy_nonexistent_tool")
        assert results == []

    def test_search_returns_list(self):
        results = reg_mod.search_clis("blender")
        assert isinstance(results, list)

    def test_search_partial_match(self):
        results = reg_mod.search_clis("edi")  # matches "editor", "editing"
        assert len(results) > 0

    def test_search_ai_category(self):
        results = reg_mod.search_clis("ai")
        names = [c["name"] for c in results]
        assert "ollama" in names or "comfyui" in names


class TestRegistryGetCliInfo:
    def test_get_known_cli(self):
        info = reg_mod.get_cli_info("blender")
        assert info is not None
        assert info["name"] == "blender"

    def test_get_known_cli_case_insensitive(self):
        info = reg_mod.get_cli_info("GIMP")
        assert info is not None
        assert info["name"] == "gimp"

    def test_get_unknown_cli_returns_none(self):
        result = reg_mod.get_cli_info("nonexistent_cli_xyz")
        assert result is None

    def test_get_cli_has_install_cmd(self):
        info = reg_mod.get_cli_info("audacity")
        assert "install_cmd" in info
        assert "pip install" in info["install_cmd"]

    def test_get_cli_has_entry_point(self):
        info = reg_mod.get_cli_info("gimp")
        assert info["entry_point"] == "cli-anything-gimp"


class TestRegistryCategories:
    def test_list_categories_returns_list(self):
        cats = reg_mod.list_categories()
        assert isinstance(cats, list)

    def test_list_categories_sorted(self):
        cats = reg_mod.list_categories()
        assert cats == sorted(cats)

    def test_list_categories_includes_3d(self):
        assert "3d" in reg_mod.list_categories()

    def test_list_categories_includes_image(self):
        assert "image" in reg_mod.list_categories()

    def test_list_categories_includes_ai(self):
        assert "ai" in reg_mod.list_categories()

    def test_filter_by_category_image(self):
        results = reg_mod.filter_by_category("image")
        assert len(results) == 2  # gimp, inkscape
        names = [c["name"] for c in results]
        assert "gimp" in names
        assert "inkscape" in names

    def test_filter_by_category_3d(self):
        results = reg_mod.filter_by_category("3d")
        names = [c["name"] for c in results]
        assert "blender" in names
        assert "freecad" in names

    def test_filter_by_category_no_results(self):
        results = reg_mod.filter_by_category("nonexistent_category")
        assert results == []

    def test_filter_by_category_case_insensitive(self):
        results = reg_mod.filter_by_category("AI")
        assert len(results) > 0


class TestRegistryStats:
    def test_stats_returns_dict(self):
        stats = reg_mod.get_registry_stats()
        assert isinstance(stats, dict)

    def test_stats_has_total(self):
        stats = reg_mod.get_registry_stats()
        assert "total" in stats
        assert stats["total"] == 10

    def test_stats_has_categories(self):
        stats = reg_mod.get_registry_stats()
        assert "categories" in stats
        assert isinstance(stats["categories"], dict)

    def test_stats_has_source(self):
        stats = reg_mod.get_registry_stats()
        assert "source" in stats
        assert "clianything" in stats["source"]

    def test_stats_has_registry_url(self):
        stats = reg_mod.get_registry_stats()
        assert "registry_url" in stats

    def test_stats_category_counts_correct(self):
        stats = reg_mod.get_registry_stats()
        cats = stats["categories"]
        assert cats.get("3d") == 2   # blender, freecad
        assert cats.get("image") == 2  # gimp, inkscape
        assert cats.get("ai") == 2   # ollama, comfyui
        assert cats.get("video") == 2  # kdenlive, obs
        assert cats.get("audio") == 1  # audacity
        assert cats.get("office") == 1  # libreoffice


# ══════════════════════════════════════════════════════════════════
# INSTALLER TESTS  (18)
# ══════════════════════════════════════════════════════════════════


class TestIsInstalled:
    def test_is_installed_true_when_which_finds(self, monkeypatch):
        monkeypatch.setattr("shutil.which", lambda ep: "/usr/bin/cli-anything-blender")
        assert inst_mod.is_installed("cli-anything-blender") is True

    def test_is_installed_false_when_which_returns_none(self, monkeypatch):
        monkeypatch.setattr("shutil.which", lambda ep: None)
        assert inst_mod.is_installed("cli-anything-nothere") is False

    def test_is_installed_checks_exact_entry_point(self, monkeypatch):
        checked = []
        def mock_which(ep):
            checked.append(ep)
            return None
        monkeypatch.setattr("shutil.which", mock_which)
        inst_mod.is_installed("cli-anything-gimp")
        assert "cli-anything-gimp" in checked


class TestInstallCli:
    def test_install_known_cli_already_installed(self, monkeypatch):
        monkeypatch.setattr(inst_mod, "is_installed", lambda ep: True)
        result = inst_mod.install_cli("blender")
        assert result["status"] == "already_installed"
        assert result["name"] == "blender"
        assert "entry_point" in result
        assert "install_cmd" in result

    def test_install_unknown_cli_raises_valueerror(self):
        with pytest.raises(ValueError, match="not found in registry"):
            inst_mod.install_cli("this_cli_does_not_exist_xyz")

    def test_install_success(self, monkeypatch):
        monkeypatch.setattr(inst_mod, "is_installed", lambda ep: False)
        mock_result = MagicMock()
        mock_result.returncode = 0
        mock_result.stdout = "Successfully installed"
        mock_result.stderr = ""
        monkeypatch.setattr("subprocess.run", lambda *a, **kw: mock_result)
        result = inst_mod.install_cli("gimp")
        assert result["status"] == "installed"
        assert result["name"] == "gimp"
        assert result["return_code"] == 0

    def test_install_failure(self, monkeypatch):
        monkeypatch.setattr(inst_mod, "is_installed", lambda ep: False)
        mock_result = MagicMock()
        mock_result.returncode = 1
        mock_result.stdout = ""
        mock_result.stderr = "ERROR: No matching distribution found"
        monkeypatch.setattr("subprocess.run", lambda *a, **kw: mock_result)
        result = inst_mod.install_cli("audacity")
        assert result["status"] == "failed"
        assert result["return_code"] == 1

    def test_install_result_has_required_keys_on_success(self, monkeypatch):
        monkeypatch.setattr(inst_mod, "is_installed", lambda ep: False)
        mock_result = MagicMock()
        mock_result.returncode = 0
        mock_result.stdout = "ok"
        mock_result.stderr = ""
        monkeypatch.setattr("subprocess.run", lambda *a, **kw: mock_result)
        result = inst_mod.install_cli("gimp")
        for key in ("name", "status", "entry_point", "install_cmd", "return_code"):
            assert key in result

    def test_install_cmd_uses_pip(self, monkeypatch):
        monkeypatch.setattr(inst_mod, "is_installed", lambda ep: False)
        calls = []
        mock_result = MagicMock()
        mock_result.returncode = 0
        mock_result.stdout = ""
        mock_result.stderr = ""
        def capture_run(cmd, **kw):
            calls.append(cmd)
            return mock_result
        monkeypatch.setattr("subprocess.run", capture_run)
        inst_mod.install_cli("blender")
        assert len(calls) == 1
        assert "pip" in calls[0][1] or "pip" in str(calls[0])

    def test_install_stdout_truncated_to_500(self, monkeypatch):
        monkeypatch.setattr(inst_mod, "is_installed", lambda ep: False)
        mock_result = MagicMock()
        mock_result.returncode = 0
        mock_result.stdout = "x" * 2000
        mock_result.stderr = ""
        monkeypatch.setattr("subprocess.run", lambda *a, **kw: mock_result)
        result = inst_mod.install_cli("gimp")
        assert len(result["stdout"]) <= 500


class TestUninstallCli:
    def test_uninstall_success(self, monkeypatch):
        mock_result = MagicMock()
        mock_result.returncode = 0
        monkeypatch.setattr("subprocess.run", lambda *a, **kw: mock_result)
        result = inst_mod.uninstall_cli("gimp")
        assert result["status"] == "uninstalled"
        assert result["name"] == "gimp"

    def test_uninstall_failure(self, monkeypatch):
        mock_result = MagicMock()
        mock_result.returncode = 1
        monkeypatch.setattr("subprocess.run", lambda *a, **kw: mock_result)
        result = inst_mod.uninstall_cli("nonexistent")
        assert result["status"] == "failed"

    def test_uninstall_result_has_package(self, monkeypatch):
        mock_result = MagicMock()
        mock_result.returncode = 0
        monkeypatch.setattr("subprocess.run", lambda *a, **kw: mock_result)
        result = inst_mod.uninstall_cli("blender")
        assert "package" in result

    def test_uninstall_unknown_cli_uses_fallback_package(self, monkeypatch):
        mock_result = MagicMock()
        mock_result.returncode = 0
        monkeypatch.setattr("subprocess.run", lambda *a, **kw: mock_result)
        result = inst_mod.uninstall_cli("unknown_xyz_tool")
        assert "cli-anything-unknown_xyz_tool" in result["package"]


class TestListInstalled:
    def test_list_installed_empty_when_nothing_on_path(self, monkeypatch):
        monkeypatch.setattr("shutil.which", lambda ep: None)
        result = inst_mod.list_installed()
        assert result == []

    def test_list_installed_finds_blender(self, monkeypatch):
        def mock_which(ep):
            return "/usr/bin/" + ep if "blender" in ep else None
        monkeypatch.setattr("shutil.which", mock_which)
        result = inst_mod.list_installed()
        names = [r["name"] for r in result]
        assert "blender" in names

    def test_list_installed_result_has_required_keys(self, monkeypatch):
        def mock_which(ep):
            return "/usr/bin/" + ep if "blender" in ep else None
        monkeypatch.setattr("shutil.which", mock_which)
        result = inst_mod.list_installed()
        if result:
            r = result[0]
            for key in ("name", "display_name", "entry_point", "description", "category"):
                assert key in r


# ══════════════════════════════════════════════════════════════════
# RUNNER TESTS  (20)
# ══════════════════════════════════════════════════════════════════


class TestGetEntryPoint:
    def test_returns_none_when_not_installed(self, monkeypatch):
        monkeypatch.setattr("shutil.which", lambda ep: None)
        result = runner_mod.get_entry_point("blender")
        assert result is None

    def test_returns_entry_point_when_found(self, monkeypatch):
        monkeypatch.setattr(
            "shutil.which",
            lambda ep: "/usr/bin/cli-anything-blender" if "blender" in ep else None,
        )
        result = runner_mod.get_entry_point("blender")
        assert result is not None
        assert "blender" in result

    def test_tries_dash_variant(self, monkeypatch):
        """Should try cli-anything-my-tool when cli-anything-my_tool not found."""
        checked = []
        def mock_which(ep):
            checked.append(ep)
            return "/usr/bin/" + ep if "-" in ep and "_" not in ep else None
        monkeypatch.setattr("shutil.which", mock_which)
        runner_mod.get_entry_point("my_tool")
        assert "cli-anything-my-tool" in checked

    def test_tries_underscore_variant(self, monkeypatch):
        checked = []
        def mock_which(ep):
            checked.append(ep)
            return None
        monkeypatch.setattr("shutil.which", mock_which)
        runner_mod.get_entry_point("my-tool")
        assert "cli-anything-my_tool" in checked


class TestRunCommand:
    def test_raises_when_not_installed(self, monkeypatch):
        monkeypatch.setattr("shutil.which", lambda ep: None)
        with pytest.raises(RuntimeError, match="not installed"):
            runner_mod.run_command("notinstalled", "project list")

    def test_returns_structured_dict_on_success(self, monkeypatch):
        monkeypatch.setattr(
            "shutil.which",
            lambda ep: "/usr/bin/" + ep if "blender" in ep else None,
        )
        mock_result = MagicMock()
        mock_result.returncode = 0
        mock_result.stdout = '{"status": "ok"}'
        mock_result.stderr = ""
        monkeypatch.setattr("subprocess.run", lambda *a, **kw: mock_result)
        result = runner_mod.run_command("blender", "scene new")
        assert "stdout" in result
        assert "stderr" in result
        assert "return_code" in result
        assert "parsed_json" in result
        assert "success" in result
        assert "command" in result

    def test_parses_json_stdout(self, monkeypatch):
        monkeypatch.setattr(
            "shutil.which",
            lambda ep: "/usr/bin/" + ep if "gimp" in ep else None,
        )
        mock_result = MagicMock()
        mock_result.returncode = 0
        mock_result.stdout = '{"project": "MyProject", "width": 1920}'
        mock_result.stderr = ""
        monkeypatch.setattr("subprocess.run", lambda *a, **kw: mock_result)
        result = runner_mod.run_command("gimp", "project new")
        assert result["parsed_json"] == {"project": "MyProject", "width": 1920}

    def test_falls_back_to_raw_when_not_json(self, monkeypatch):
        monkeypatch.setattr(
            "shutil.which",
            lambda ep: "/usr/bin/" + ep if "gimp" in ep else None,
        )
        mock_result = MagicMock()
        mock_result.returncode = 0
        mock_result.stdout = "Project created successfully"
        mock_result.stderr = ""
        monkeypatch.setattr("subprocess.run", lambda *a, **kw: mock_result)
        result = runner_mod.run_command("gimp", "project new")
        assert result["parsed_json"] == {"raw": "Project created successfully"}

    def test_parsed_json_none_when_empty_stdout(self, monkeypatch):
        monkeypatch.setattr(
            "shutil.which",
            lambda ep: "/usr/bin/" + ep if "gimp" in ep else None,
        )
        mock_result = MagicMock()
        mock_result.returncode = 0
        mock_result.stdout = ""
        mock_result.stderr = ""
        monkeypatch.setattr("subprocess.run", lambda *a, **kw: mock_result)
        result = runner_mod.run_command("gimp", "project new")
        assert result["parsed_json"] is None

    def test_timeout_returns_error_dict(self, monkeypatch):
        monkeypatch.setattr(
            "shutil.which",
            lambda ep: "/usr/bin/" + ep if "gimp" in ep else None,
        )
        def raise_timeout(*a, **kw):
            raise subprocess.TimeoutExpired("cmd", 5)
        monkeypatch.setattr("subprocess.run", raise_timeout)
        result = runner_mod.run_command("gimp", "project new", timeout=5)
        assert result["return_code"] == -1
        assert result["error"] == "timeout"

    def test_file_not_found_returns_error_dict(self, monkeypatch):
        monkeypatch.setattr(
            "shutil.which",
            lambda ep: "/usr/bin/" + ep if "gimp" in ep else None,
        )
        def raise_fnf(*a, **kw):
            raise FileNotFoundError
        monkeypatch.setattr("subprocess.run", raise_fnf)
        result = runner_mod.run_command("gimp", "project new")
        assert result["return_code"] == -1
        assert result["error"] == "not_found"

    def test_success_false_when_returncode_nonzero(self, monkeypatch):
        monkeypatch.setattr(
            "shutil.which",
            lambda ep: "/usr/bin/" + ep if "blender" in ep else None,
        )
        mock_result = MagicMock()
        mock_result.returncode = 1
        mock_result.stdout = ""
        mock_result.stderr = "Error occurred"
        monkeypatch.setattr("subprocess.run", lambda *a, **kw: mock_result)
        result = runner_mod.run_command("blender", "bad command")
        assert result["success"] is False

    def test_adds_json_flag_by_default(self, monkeypatch):
        monkeypatch.setattr(
            "shutil.which",
            lambda ep: "/usr/bin/cli-anything-blender" if "blender" in ep else None,
        )
        captured_cmd = []
        mock_result = MagicMock()
        mock_result.returncode = 0
        mock_result.stdout = "{}"
        mock_result.stderr = ""
        def capture_run(cmd, **kw):
            captured_cmd.extend(cmd)
            return mock_result
        monkeypatch.setattr("subprocess.run", capture_run)
        runner_mod.run_command("blender", "scene new", use_json=True)
        assert "--json" in captured_cmd

    def test_no_json_flag_when_use_json_false(self, monkeypatch):
        monkeypatch.setattr(
            "shutil.which",
            lambda ep: "/usr/bin/cli-anything-blender" if "blender" in ep else None,
        )
        captured_cmd = []
        mock_result = MagicMock()
        mock_result.returncode = 0
        mock_result.stdout = "ok"
        mock_result.stderr = ""
        def capture_run(cmd, **kw):
            captured_cmd.extend(cmd)
            return mock_result
        monkeypatch.setattr("subprocess.run", capture_run)
        runner_mod.run_command("blender", "scene new", use_json=False)
        assert "--json" not in captured_cmd

    def test_extra_args_appended(self, monkeypatch):
        monkeypatch.setattr(
            "shutil.which",
            lambda ep: "/usr/bin/cli-anything-blender" if "blender" in ep else None,
        )
        captured_cmd = []
        mock_result = MagicMock()
        mock_result.returncode = 0
        mock_result.stdout = "{}"
        mock_result.stderr = ""
        def capture_run(cmd, **kw):
            captured_cmd.extend(cmd)
            return mock_result
        monkeypatch.setattr("subprocess.run", capture_run)
        runner_mod.run_command("blender", "scene new", args=["--name", "MyScene"])
        assert "--name" in captured_cmd
        assert "MyScene" in captured_cmd


class TestGetHelp:
    def test_raises_when_not_installed(self, monkeypatch):
        monkeypatch.setattr("shutil.which", lambda ep: None)
        with pytest.raises(RuntimeError, match="not installed"):
            runner_mod.get_help("notinstalled")

    def test_returns_dict_with_help(self, monkeypatch):
        monkeypatch.setattr(
            "shutil.which",
            lambda ep: "/usr/bin/" + ep if "gimp" in ep else None,
        )
        mock_result = MagicMock()
        mock_result.returncode = 0
        mock_result.stdout = "Usage: cli-anything-gimp [OPTIONS] COMMAND"
        mock_result.stderr = ""
        monkeypatch.setattr("subprocess.run", lambda *a, **kw: mock_result)
        result = runner_mod.get_help("gimp")
        assert "help" in result
        assert "cli" in result
        assert result["cli"] == "gimp"

    def test_uses_stderr_as_fallback(self, monkeypatch):
        monkeypatch.setattr(
            "shutil.which",
            lambda ep: "/usr/bin/" + ep if "gimp" in ep else None,
        )
        mock_result = MagicMock()
        mock_result.returncode = 0
        mock_result.stdout = ""
        mock_result.stderr = "Usage: cli-anything-gimp [OPTIONS]"
        monkeypatch.setattr("subprocess.run", lambda *a, **kw: mock_result)
        result = runner_mod.get_help("gimp")
        assert "Usage" in result["help"]

    def test_get_command_help_raises_when_not_installed(self, monkeypatch):
        monkeypatch.setattr("shutil.which", lambda ep: None)
        with pytest.raises(RuntimeError, match="not installed"):
            runner_mod.get_command_help("notinstalled", "scene")

    def test_get_command_help_returns_dict(self, monkeypatch):
        monkeypatch.setattr(
            "shutil.which",
            lambda ep: "/usr/bin/" + ep if "blender" in ep else None,
        )
        mock_result = MagicMock()
        mock_result.returncode = 0
        mock_result.stdout = "Usage: scene [OPTIONS]"
        mock_result.stderr = ""
        monkeypatch.setattr("subprocess.run", lambda *a, **kw: mock_result)
        result = runner_mod.get_command_help("blender", "scene")
        assert "help" in result
        assert result["cli"] == "blender"
        assert result["command"] == "scene"


# ══════════════════════════════════════════════════════════════════
# SESSION TESTS  (16)
# ══════════════════════════════════════════════════════════════════


class TestCreateSession:
    def test_create_returns_session_id(self, monkeypatch):
        monkeypatch.setattr("shutil.which", lambda ep: "/usr/bin/" + ep if "blender" in ep else None)
        result = sess_mod.create_session("blender")
        assert "session_id" in result
        assert len(result["session_id"]) > 0

    def test_create_returns_cli_name(self, monkeypatch):
        monkeypatch.setattr("shutil.which", lambda ep: "/usr/bin/" + ep if "gimp" in ep else None)
        result = sess_mod.create_session("gimp")
        assert result["cli"] == "gimp"

    def test_create_status_is_created(self, monkeypatch):
        monkeypatch.setattr("shutil.which", lambda ep: "/usr/bin/" + ep if "gimp" in ep else None)
        result = sess_mod.create_session("gimp")
        assert result["status"] == "created"

    def test_create_raises_when_not_installed(self, monkeypatch):
        monkeypatch.setattr("shutil.which", lambda ep: None)
        with pytest.raises(RuntimeError, match="not installed"):
            sess_mod.create_session("blender")

    def test_create_session_has_note(self, monkeypatch):
        monkeypatch.setattr("shutil.which", lambda ep: "/usr/bin/" + ep if "blender" in ep else None)
        result = sess_mod.create_session("blender")
        assert "note" in result

    def test_each_session_gets_unique_id(self, monkeypatch):
        monkeypatch.setattr("shutil.which", lambda ep: "/usr/bin/" + ep if ep else None)
        s1 = sess_mod.create_session("blender")
        s2 = sess_mod.create_session("gimp")
        assert s1["session_id"] != s2["session_id"]


class TestSendCommand:
    def _create_session(self, monkeypatch, cli="blender"):
        monkeypatch.setattr("shutil.which", lambda ep: "/usr/bin/" + ep if ep else None)
        return sess_mod.create_session(cli)["session_id"]

    def test_send_command_returns_dict(self, monkeypatch):
        sid = self._create_session(monkeypatch)
        mock_result = MagicMock()
        mock_result.returncode = 0
        mock_result.stdout = '{"ok": true}'
        mock_result.stderr = ""
        monkeypatch.setattr("subprocess.run", lambda *a, **kw: mock_result)
        result = sess_mod.send_command(sid, "scene new")
        assert isinstance(result, dict)

    def test_send_command_returns_session_id(self, monkeypatch):
        sid = self._create_session(monkeypatch)
        mock_result = MagicMock()
        mock_result.returncode = 0
        mock_result.stdout = "{}"
        mock_result.stderr = ""
        monkeypatch.setattr("subprocess.run", lambda *a, **kw: mock_result)
        result = sess_mod.send_command(sid, "scene new")
        assert result["session_id"] == sid

    def test_send_command_parses_json(self, monkeypatch):
        sid = self._create_session(monkeypatch)
        mock_result = MagicMock()
        mock_result.returncode = 0
        mock_result.stdout = '{"items": [1, 2, 3]}'
        mock_result.stderr = ""
        monkeypatch.setattr("subprocess.run", lambda *a, **kw: mock_result)
        result = sess_mod.send_command(sid, "list")
        assert result["result"] == {"items": [1, 2, 3]}

    def test_send_command_raises_on_unknown_session(self):
        with pytest.raises(KeyError, match="not found"):
            sess_mod.send_command("deadbeef", "any command")

    def test_send_command_raises_on_closed_session(self, monkeypatch):
        sid = self._create_session(monkeypatch)
        sess_mod.close_session(sid)
        with pytest.raises(RuntimeError, match="no longer active"):
            sess_mod.send_command(sid, "scene new")

    def test_send_command_timeout_returns_error(self, monkeypatch):
        sid = self._create_session(monkeypatch)
        def raise_timeout(*a, **kw):
            raise subprocess.TimeoutExpired("cmd", 5)
        monkeypatch.setattr("subprocess.run", raise_timeout)
        result = sess_mod.send_command(sid, "long command", timeout=5)
        assert result["error"] == "timeout"
        assert result["return_code"] == -1


class TestSessionInfo:
    def test_get_session_info_known(self, monkeypatch):
        monkeypatch.setattr("shutil.which", lambda ep: "/usr/bin/" + ep if ep else None)
        sid = sess_mod.create_session("blender")["session_id"]
        info = sess_mod.get_session_info(sid)
        assert info["id"] == sid
        assert info["cli"] == "blender"

    def test_get_session_info_has_active(self, monkeypatch):
        monkeypatch.setattr("shutil.which", lambda ep: "/usr/bin/" + ep if ep else None)
        sid = sess_mod.create_session("blender")["session_id"]
        info = sess_mod.get_session_info(sid)
        assert "active" in info
        assert info["active"] is True

    def test_get_session_info_raises_on_unknown(self):
        with pytest.raises(KeyError, match="not found"):
            sess_mod.get_session_info("deadbeef")

    def test_get_session_info_has_command_count(self, monkeypatch):
        monkeypatch.setattr("shutil.which", lambda ep: "/usr/bin/" + ep if ep else None)
        sid = sess_mod.create_session("gimp")["session_id"]
        info = sess_mod.get_session_info(sid)
        assert "command_count" in info
        assert info["command_count"] == 0


class TestCloseSession:
    def test_close_marks_inactive(self, monkeypatch):
        monkeypatch.setattr("shutil.which", lambda ep: "/usr/bin/" + ep if ep else None)
        sid = sess_mod.create_session("blender")["session_id"]
        sess_mod.close_session(sid)
        info = sess_mod.get_session_info(sid)
        assert info["active"] is False

    def test_close_returns_status_closed(self, monkeypatch):
        monkeypatch.setattr("shutil.which", lambda ep: "/usr/bin/" + ep if ep else None)
        sid = sess_mod.create_session("blender")["session_id"]
        result = sess_mod.close_session(sid)
        assert result["status"] == "closed"
        assert result["session_id"] == sid

    def test_close_raises_on_unknown_session(self):
        with pytest.raises(KeyError, match="not found"):
            sess_mod.close_session("deadbeef")


class TestListSessions:
    def test_list_empty_initially(self):
        result = sess_mod.list_sessions()
        assert result == []

    def test_list_shows_created_sessions(self, monkeypatch):
        monkeypatch.setattr("shutil.which", lambda ep: "/usr/bin/" + ep if ep else None)
        sess_mod.create_session("blender")
        sess_mod.create_session("gimp")
        result = sess_mod.list_sessions()
        assert len(result) == 2

    def test_list_session_has_required_keys(self, monkeypatch):
        monkeypatch.setattr("shutil.which", lambda ep: "/usr/bin/" + ep if ep else None)
        sess_mod.create_session("blender")
        result = sess_mod.list_sessions()
        s = result[0]
        for key in ("id", "cli", "active", "command_count", "created_at"):
            assert key in s

    def test_list_includes_closed_sessions(self, monkeypatch):
        monkeypatch.setattr("shutil.which", lambda ep: "/usr/bin/" + ep if ep else None)
        sid = sess_mod.create_session("blender")["session_id"]
        sess_mod.close_session(sid)
        result = sess_mod.list_sessions()
        assert len(result) == 1
        assert result[0]["active"] is False


# ══════════════════════════════════════════════════════════════════
# STATE TESTS  (10)
# ══════════════════════════════════════════════════════════════════


class TestCLIHubState:
    def test_initial_status(self):
        state = CLIHubState()
        s = state.status()
        assert s["session_count"] == 0
        assert s["active_sessions"] == 0
        assert s["registry_cached"] is False
        assert s["registry_age_seconds"] is None

    def test_add_session(self):
        state = CLIHubState()
        state.add_session("abc123", "blender")
        assert state.session_count() == 1

    def test_get_session(self):
        state = CLIHubState()
        state.add_session("abc123", "gimp")
        s = state.get_session("abc123")
        assert s is not None
        assert s["cli"] == "gimp"

    def test_get_unknown_session_returns_none(self):
        state = CLIHubState()
        assert state.get_session("xyz") is None

    def test_mark_session_inactive(self):
        state = CLIHubState()
        state.add_session("abc123", "blender")
        state.mark_session_active("abc123", False)
        assert state.get_session("abc123")["active"] is False

    def test_active_session_count(self):
        state = CLIHubState()
        state.add_session("s1", "blender")
        state.add_session("s2", "gimp")
        state.mark_session_active("s2", False)
        assert state.active_session_count() == 1

    def test_registry_cache_set_and_get(self):
        state = CLIHubState()
        state.set_registry_cache({"clis": [{"name": "blender"}]})
        cached = state.get_registry_cache()
        assert cached is not None
        assert cached["clis"][0]["name"] == "blender"

    def test_registry_cache_cleared(self):
        state = CLIHubState()
        state.set_registry_cache({"clis": []})
        state.clear_registry_cache()
        assert state.get_registry_cache() is None

    def test_registry_cache_expired(self):
        state = CLIHubState()
        state._registry_ttl = 0  # immediate expiry
        state.set_registry_cache({"clis": []})
        time.sleep(0.01)
        assert state.get_registry_cache() is None

    def test_increment_command_count(self):
        state = CLIHubState()
        state.add_session("s1", "blender")
        state.increment_command_count("s1")
        state.increment_command_count("s1")
        assert state.get_session("s1")["command_count"] == 2
