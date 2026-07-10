import json
import sys
from io import StringIO
from pathlib import Path


def test_injects_wiki_index_when_present(tmp_path, monkeypatch, capsys):
    monkeypatch.chdir(tmp_path)
    wiki = tmp_path / "wiki"
    wiki.mkdir()
    (wiki / "index.md").write_text(
        "# MyRepo Wiki Index\n\n## Entities\n- [GemsService](entities/GemsService.md)\n",
        encoding="utf-8",
    )
    (wiki / ".source-map.json").write_text(
        '{"gems_service.py": ["wiki/entities/GemsService.md"]}', encoding="utf-8"
    )
    monkeypatch.setattr("sys.stdin", StringIO('{"session_id": "abc123"}'))
    from session_start import main
    main()
    out = capsys.readouterr().out
    assert "Wiki active" in out
    assert "MyRepo Wiki Index" in out


def test_no_wiki_exits_silently(tmp_path, monkeypatch, capsys):
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr("sys.stdin", StringIO('{"session_id": "abc123"}'))
    from session_start import main
    main()
    out = capsys.readouterr().out
    assert out == ""


def test_clears_session_reads_tmp(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    wiki = tmp_path / "wiki"
    wiki.mkdir()
    (wiki / "index.md").write_text("# Wiki\n", encoding="utf-8")
    stale_tmp = wiki / ".session-reads.tmp"
    stale_tmp.write_text("wiki/entities/Old.md\n", encoding="utf-8")
    monkeypatch.setattr("sys.stdin", StringIO('{"session_id": "abc123"}'))
    from session_start import main
    main()
    assert stale_tmp.read_text() == ""
