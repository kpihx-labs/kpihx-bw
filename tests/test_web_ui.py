from unittest.mock import patch, MagicMock

import k_bw.web_ui as web_ui
from k_bw.web_ui import (
    ThreadingHTTPServer,
    WebHITLManager,
    _build_subject_alt_names,
    _build_openssl_config,
    _generate_self_signed_cert,
    _hitl_url,
)


class _FakeHTTPServer:
    """Minimal server double that immediately records an approval decision."""

    def __init__(self, address, handler):
        self.address = address
        self.socket = MagicMock()

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False

    def serve_forever(self):
        web_ui._hitl_response = {"approved": True}


def test_threading_http_server_reuses_address():
    assert ThreadingHTTPServer.allow_reuse_address is True


def test_subject_alt_names_cover_loopback_and_custom_host():
    entries = _build_subject_alt_names("vault.local")
    assert "DNS:localhost" in entries
    assert "IP:127.0.0.1" in entries
    assert "DNS:vault.local" in entries


def test_openssl_config_contains_subject_alt_name_extension():
    config = _build_openssl_config("127.0.0.1")
    assert "subjectAltName" in config
    assert "IP:127.0.0.1" in config
    assert "DNS:localhost" in config


@patch("k_bw.web_ui.subprocess.run")
def test_generate_self_signed_cert_returns_bundle_with_san_ready_config(mock_run):
    def fake_run(cmd, check, capture_output):
        key_path = cmd[cmd.index("-keyout") + 1]
        cert_path = cmd[cmd.index("-out") + 1]
        with open(key_path, "wb") as key_file:
            key_file.write(b"KEY")
        with open(cert_path, "wb") as cert_file:
            cert_file.write(b"CERT")
        return None

    mock_run.side_effect = fake_run

    bundle = _generate_self_signed_cert("localhost")

    assert bundle is not None
    bundle_path, cleanup_paths, temp_dir = bundle
    assert bundle_path.endswith("bundle.pem")
    assert any(path.endswith("openssl.cnf") for path in cleanup_paths)
    assert temp_dir
    with open(bundle_path, "rb") as bundle_file:
        assert bundle_file.read() == b"KEYCERT"


def test_hitl_url_defaults_to_loopback_http_and_opt_in_tls():
    assert _hitl_url("127.0.0.1", 1138, "tok") == "http://127.0.0.1:1138/?token=tok"
    assert _hitl_url("0.0.0.0", 43123, "tok", use_https=True) == "https://0.0.0.0:43123/?token=tok"


def test_request_approval_uses_plain_http_without_self_signed_cert(monkeypatch):
    """Loopback HITL must not raise Edge's 'Your connection isn't private' screen."""
    opened = []
    monkeypatch.setattr("k_bw.config.HITL_USE_HTTPS", False)
    monkeypatch.setattr(web_ui, "ThreadingHTTPServer", _FakeHTTPServer)
    monkeypatch.setattr(web_ui.webbrowser, "open", opened.append)

    with patch.object(web_ui, "_generate_self_signed_cert") as mock_cert, \
         patch.object(web_ui.ssl, "SSLContext") as mock_ssl:
        result = WebHITLManager.request_approval({"rationale": "test"})

    assert result == {"approved": True}
    mock_cert.assert_not_called()
    mock_ssl.assert_not_called()
    assert len(opened) == 1
    assert opened[0].startswith("http://127.0.0.1:")
    assert "?token=" in opened[0]


def test_request_approval_enables_tls_only_when_explicitly_requested(monkeypatch, tmp_path):
    opened = []
    monkeypatch.setattr("k_bw.config.HITL_USE_HTTPS", True)
    monkeypatch.setattr(web_ui, "ThreadingHTTPServer", _FakeHTTPServer)
    monkeypatch.setattr(web_ui.webbrowser, "open", opened.append)
    bundle = tmp_path / "bundle.pem"

    with patch.object(
        web_ui, "_generate_self_signed_cert",
        return_value=(str(bundle), [str(bundle)], str(tmp_path)),
    ), patch.object(web_ui.ssl, "SSLContext") as mock_ssl:
        result = WebHITLManager.request_approval({"rationale": "test"})

    assert result == {"approved": True}
    mock_ssl.assert_called_once()
    assert len(opened) == 1
    assert opened[0].startswith("https://127.0.0.1:")
