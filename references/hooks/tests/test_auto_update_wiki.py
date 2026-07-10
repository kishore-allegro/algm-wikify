import json
import pytest
from pathlib import Path
from unittest.mock import patch, MagicMock


def test_exits_0_when_no_stale_files(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    wiki = tmp_path / "wiki"
    wiki.mkdir()
    (wiki / ".source-map.json").write_text("{}", encoding="utf-8")
    (wiki / ".stale").write_text(
        '{"files": [], "stale_since": "2026-07-10"}', encoding="utf-8"
    )
    monkeypatch.setenv("ANTHROPIC_API_KEY", "k")
    monkeypatch.setenv("ANTHROPIC_BASE_URL", "https://gw")
    mock_client = MagicMock()
    with patch("anthropic.Anthropic", return_value=mock_client):
        with pytest.raises(SystemExit) as exc:
            from auto_update_wiki import main
            main(["--from-stale"])
    assert exc.value.code == 0
    mock_client.messages.create.assert_not_called()


def test_updates_stale_wiki_page(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    wiki = tmp_path / "wiki" / "entities"
    wiki.mkdir(parents=True)
    (tmp_path / "wiki" / ".source-map.json").write_text(
        '{"gems_service.py": ["wiki/entities/GemsService.md"]}', encoding="utf-8"
    )
    (tmp_path / "wiki" / ".stale").write_text(
        '{"files": ["gems_service.py"], "stale_since": "2026-07-09"}',
        encoding="utf-8",
    )
    (wiki / "GemsService.md").write_text(
        "<!-- last_updated: 2026-07-09 -->\nOld content.", encoding="utf-8"
    )
    (tmp_path / "gems_service.py").write_text("def new_method(): pass", encoding="utf-8")
    monkeypatch.setenv("ANTHROPIC_API_KEY", "k")
    monkeypatch.setenv("ANTHROPIC_BASE_URL", "https://gw")

    mock_response = MagicMock()
    mock_response.content = [
        MagicMock(text="<!-- last_updated: 2026-07-10 -->\nUpdated content.")
    ]
    mock_client = MagicMock()
    mock_client.messages.create.return_value = mock_response

    with patch("anthropic.Anthropic", return_value=mock_client), \
         patch("subprocess.run") as mock_run:
        mock_run.return_value = MagicMock(returncode=0)
        from auto_update_wiki import main
        with pytest.raises(SystemExit):
            main(["--from-stale"])

    updated = (wiki / "GemsService.md").read_text(encoding="utf-8")
    assert "Updated content." in updated
    assert not (tmp_path / "wiki" / ".stale").exists()
