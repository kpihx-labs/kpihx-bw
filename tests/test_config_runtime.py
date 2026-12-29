import importlib
from pathlib import Path

import k_bw.config as config_module


def test_config_path_can_target_mutable_runtime_file(monkeypatch, tmp_path):
    runtime_config = tmp_path / "runtime" / "config.yaml"
    monkeypatch.setenv("K_BW_CONFIG_PATH", str(runtime_config))
    config = importlib.reload(config_module)
    try:
        assert config.CONFIG_PATH == runtime_config
        # Missing runtime file should still expose the bundled default text.
        assert "proxy:" in config.dump_config_text()

        saved = config.write_config_text("proxy:\n  max_batch_size: 23\n")

        assert saved["proxy"]["max_batch_size"] == 23
        assert runtime_config.exists()
        assert config.get_config_value("proxy.max_batch_size") == 23
    finally:
        monkeypatch.delenv("K_BW_CONFIG_PATH", raising=False)
        importlib.reload(config_module)


def test_hitl_https_is_opt_in_for_loopback(monkeypatch):
    """Loopback HITL defaults to plain HTTP; TLS requires explicit opt-in."""
    monkeypatch.delenv("HITL_USE_HTTPS", raising=False)
    config = importlib.reload(config_module)
    try:
        assert config.HITL_HOST == "127.0.0.1"
        assert config.HITL_USE_HTTPS is False
        assert config.load_config()["hitl"]["use_https"] is False

        monkeypatch.setenv("HITL_USE_HTTPS", "true")
        assert importlib.reload(config_module).HITL_USE_HTTPS is True
    finally:
        monkeypatch.delenv("HITL_USE_HTTPS", raising=False)
        importlib.reload(config_module)
