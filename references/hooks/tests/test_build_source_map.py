import json
import pytest
from pathlib import Path


def test_extracts_basename_citation(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    wiki = tmp_path / "wiki" / "entities"
    wiki.mkdir(parents=True)
    (wiki / "GemsService.md").write_text(
        "<!-- last_updated: 2026-07-10 -->\n"
        "**[HIGH]** `gems_service.py:142` -- GemsService manages gems.\n",
        encoding="utf-8",
    )
    from build_source_map import build_source_map
    result = build_source_map(tmp_path)
    assert result == {"gems_service.py": ["wiki/entities/GemsService.md"]}


def test_multiple_files_same_wiki_page(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    wiki = tmp_path / "wiki" / "entities"
    wiki.mkdir(parents=True)
    (wiki / "AuthFlow.md").write_text(
        "**[HIGH]** `auth.py:10`\n**[HIGH]** `middleware.py:55`\n"
    )
    from build_source_map import build_source_map
    result = build_source_map(tmp_path)
    assert "auth.py" in result
    assert "middleware.py" in result
    assert result["auth.py"] == ["wiki/entities/AuthFlow.md"]


def test_writes_source_map_json(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    wiki = tmp_path / "wiki"
    wiki.mkdir()
    (wiki / "index.md").write_text("**[HIGH]** `main.py:1`\n")
    from build_source_map import build_source_map, write_source_map
    result = build_source_map(tmp_path)
    write_source_map(result, tmp_path)
    written = json.loads((tmp_path / "wiki" / ".source-map.json").read_text())
    assert written == {"main.py": ["wiki/index.md"]}


def test_no_wiki_dir_returns_empty(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    from build_source_map import build_source_map
    assert build_source_map(tmp_path) == {}


def test_extracts_full_path_citation(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    wiki = tmp_path / "wiki" / "entities"
    wiki.mkdir(parents=True)
    (wiki / "Gems.md").write_text(
        "**[HIGH]** `backend/routers/gems.py:328` -- endpoint\n",
        encoding="utf-8",
    )
    from build_source_map import build_source_map
    result = build_source_map(tmp_path)
    assert "gems.py" in result
    assert result["gems.py"] == ["wiki/entities/Gems.md"]


def test_extracts_line_range_citation(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    wiki = tmp_path / "wiki" / "entities"
    wiki.mkdir(parents=True)
    (wiki / "Adapters.md").write_text(
        "**[HIGH]** `ai_adapters.py:213-219` -- summarizer\n",
        encoding="utf-8",
    )
    from build_source_map import build_source_map
    result = build_source_map(tmp_path)
    assert "ai_adapters.py" in result
