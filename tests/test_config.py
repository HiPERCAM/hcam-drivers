"""
Tests for the per-instrument configuration handling in hcam_drivers.config.
"""
import os

import configobj
import pytest
import validate

from hcam_drivers import config


class _Log:
    def __init__(self):
        self.warnings = []

    def warn(self, msg):
        self.warnings.append(msg)


class _G:
    def __init__(self):
        self.cpars = {}
        self.clog = _Log()


@pytest.fixture
def home(tmp_path, monkeypatch):
    """Points ~ at an empty temporary directory."""
    monkeypatch.setenv("HOME", str(tmp_path))
    return tmp_path


def test_user_dirs(home):
    assert config.user_dir("hipercam") == str(home / ".hdriver")
    assert config.user_dir("ultracam") == str(home / ".udriver")
    assert config.user_dir() == str(home / ".hdriver")


def test_unknown_instrument(home):
    with pytest.raises(ValueError):
        config.load_config(_G(), "ultraspec")


@pytest.mark.parametrize("instrument", ["hipercam", "ultracam"])
def test_load_package_defaults(home, instrument):
    """With no user config, the package example config is loaded and validates."""
    g = _G()
    config.load_config(g, instrument)
    assert g.clog.warnings == []
    assert set(g.cpars) == set(config.config_keys(instrument))


def test_ultracam_defaults(home):
    g = _G()
    config.load_config(g, "ultracam")
    assert g.cpars["telins_name"] == "NTT_CUBE"
    assert g.cpars["ucam_server_on"] is True
    assert g.cpars["rtplot_server_port"] == 5100
    assert g.cpars["template_dir"] == ""
    assert g.cpars["app_directory"] == "~/.udriver/apps"
    # hipercam-only keys are not present
    assert "hcam_server_on" not in g.cpars


@pytest.mark.parametrize("instrument", ["hipercam", "ultracam"])
def test_example_config_matches_spec(home, instrument):
    """The example config shipped for each instrument agrees with its spec defaults."""
    spec_defaults = configobj.ConfigObj(
        {}, configspec=config._configspec_file(instrument)
    )
    spec_defaults.validate(validate.Validator())
    g = _G()
    config.load_config(g, instrument)
    for key in config.config_keys(instrument):
        assert g.cpars[key] == spec_defaults[key], key


def test_user_config_overrides_defaults(home):
    udir = home / ".udriver"
    udir.mkdir()
    (udir / "config").write_text("expert_level = 2\nucam_server_on = 0\n")
    g = _G()
    config.load_config(g, "ultracam")
    assert g.cpars["expert_level"] == 2
    assert g.cpars["ucam_server_on"] is False
    # missing values are filled from the specification
    assert g.cpars["http_path_exec"] == "exec"


def test_invalid_value_warns(home):
    udir = home / ".udriver"
    udir.mkdir()
    (udir / "config").write_text("expert_level = lots\n")
    g = _G()
    config.load_config(g, "ultracam")
    assert len(g.clog.warnings) == 1
    assert "expert_level" in g.clog.warnings[0]


def test_write_keeps_instruments_separate(home):
    gu = _G()
    config.load_config(gu, "ultracam")
    gu.cpars["expert_level"] = 1
    config.check_user_dir(gu, "ultracam")
    config.write_config(gu, "ultracam")

    assert (home / ".udriver" / "config").exists()
    assert not (home / ".hdriver").exists()

    # hipercam still gets its own defaults
    gh = _G()
    config.load_config(gh, "hipercam")
    assert gh.cpars["expert_level"] == 0
    assert "ucam_server_on" not in gh.cpars

    # and ultracam reads back what was written
    gu2 = _G()
    config.load_config(gu2, "ultracam")
    assert gu2.cpars["expert_level"] == 1


def test_write_drops_runtime_keys(home):
    g = _G()
    config.load_config(g, "hipercam")
    g.cpars["eso_server_online"] = True
    config.check_user_dir(g, "hipercam")
    config.write_config(g, "hipercam")
    written = configobj.ConfigObj(str(home / ".hdriver" / "config"))
    assert "eso_server_online" not in written
    assert set(written) == set(config.config_keys("hipercam"))


def test_check_user_dir_creates_dirs(home):
    g = _G()
    config.load_config(g, "ultracam")
    config.check_user_dir(g, "ultracam")
    for d in (".udriver", ".udriver/apps", ".udriver/logs"):
        assert os.path.isdir(str(home / d))
