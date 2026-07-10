import pytest
from unittest.mock import patch, MagicMock


def test_exits_0_when_env_vars_missing(monkeypatch, capsys):
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    monkeypatch.delenv("ANTHROPIC_BASE_URL", raising=False)
    with pytest.raises(SystemExit) as exc:
        from verify_gateway import main
        main()
    assert exc.value.code == 0
    assert "my.allegromicro.ai" in capsys.readouterr().out


def test_exits_0_when_api_call_succeeds(monkeypatch, capsys):
    monkeypatch.setenv("ANTHROPIC_API_KEY", "test-key")
    monkeypatch.setenv("ANTHROPIC_BASE_URL", "https://gateway.example.com")
    mock_client = MagicMock()
    mock_client.messages.create.return_value = MagicMock()
    with patch("anthropic.Anthropic", return_value=mock_client):
        with pytest.raises(SystemExit) as exc:
            from verify_gateway import main
            main()
    assert exc.value.code == 0
    assert "✅" in capsys.readouterr().out
