import importlib
from pathlib import Path

import k_bw.cli_support as cli_support
import k_bw.config as config_module
from k_bw.cli_support import OutputFormat, build_temp_output_path, get_autosave_dir


def test_autosave_default_is_var_tmp_k_bw(monkeypatch):
    """Large `do` results autosave under /var/tmp/k_bw, not the volatile /tmp root."""
    monkeypatch.delenv("K_BW_AUTOSAVE_DIR", raising=False)
    config = importlib.reload(config_module)
    try:
        assert config.load_config()["output"]["autosave_directory"] == "/var/tmp/k_bw"
        assert config.AUTOSAVE_DIR == "/var/tmp/k_bw"
        assert str(get_autosave_dir()) == "/var/tmp/k_bw"

        path = build_temp_output_path("do get-vault-map", None, OutputFormat.JSON)
        assert path.parent == Path("/var/tmp/k_bw")
        assert path.suffix == ".json"
        assert "do-get-vault-map" in path.name
    finally:
        monkeypatch.delenv("K_BW_AUTOSAVE_DIR", raising=False)
        importlib.reload(config_module)


def test_autosave_directory_env_override(monkeypatch, tmp_path):
    override = tmp_path / "custom_autosave"
    monkeypatch.setenv("K_BW_AUTOSAVE_DIR", str(override))

    assert get_autosave_dir() == override
    assert build_temp_output_path("do get-vault-map", None, OutputFormat.JSON).parent == override


def test_autosave_directory_config_override(monkeypatch, tmp_path):
    runtime_config = tmp_path / "config.yaml"
    configured_dir = tmp_path / "configured_autosave"
    runtime_config.write_text(f"output:\n  autosave_directory: {configured_dir}\n", encoding="utf-8")
    monkeypatch.setenv("K_BW_CONFIG_PATH", str(runtime_config))
    monkeypatch.delenv("K_BW_AUTOSAVE_DIR", raising=False)
    config = importlib.reload(config_module)
    try:
        assert config.AUTOSAVE_DIR == str(configured_dir)
        assert get_autosave_dir() == configured_dir
    finally:
        monkeypatch.delenv("K_BW_CONFIG_PATH", raising=False)
        monkeypatch.delenv("K_BW_AUTOSAVE_DIR", raising=False)
        importlib.reload(config_module)


def test_cli_support_has_no_direct_tmp_root_autosave():
    source = Path(cli_support.__file__).read_text(encoding="utf-8")
    assert "gettempdir()" not in source
    assert "/var/tmp/k_bw" in config_module.BUNDLED_CONFIG_PATH.read_text(encoding="utf-8")
