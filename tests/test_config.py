import pytest

from python_claude import config


def test_require_env_returns_value(monkeypatch):
    monkeypatch.setenv("SOME_TEST_VAR", "value")
    assert config.require_env("SOME_TEST_VAR") == "value"


def test_require_env_missing_raises(monkeypatch):
    monkeypatch.delenv("SOME_TEST_VAR", raising=False)
    with pytest.raises(RuntimeError, match="SOME_TEST_VAR"):
        config.require_env("SOME_TEST_VAR")


def test_data_dir_is_inside_project():
    assert config.DATA_DIR == config.PROJECT_ROOT / "data"
    assert (config.PROJECT_ROOT / "pyproject.toml").exists()
