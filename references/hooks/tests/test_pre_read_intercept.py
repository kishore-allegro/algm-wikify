import json
import pytest
from io import StringIO
from pathlib import Path


def make_hook_input(file_path):
    return json.dumps({
        "session_id": "s1",
        "tool_name": "Read",
        "tool_input": {"file_path": file_path},
    })


def test_allows_unmapped_file(tmp_path, monkeypatch, capsys):
    monkeypatch.chdir(tmp_path)
    (tmp_path / "wiki").mkdir()
    (tmp_path / "wiki" / ".source-map.json").write_text("{}", encoding="utf-8")
    monkeypatch.setattr("sys.stdin", StringIO(make_hook_input("/proj/unmapped.py")))
    with pytest.raises(SystemExit) as exc:
        from pre_read_intercept import main
        main()
    assert exc.value.code == 0


def test_blocks_mapped_file_when_wiki_not_read(tmp_path, monkeypatch, capsys):
    monkeypatch.chdir(tmp_path)
    wiki = tmp_path / "wiki"
    wiki.mkdir()
    (wiki / ".source-map.json").write_text(
        '{"gems_service.py": ["wiki/entities/GemsService.md"]}', encoding="utf-8"
    )
    (wiki / ".session-reads.tmp").write_text("", encoding="utf-8")
    monkeypatch.setattr("sys.stdin", StringIO(make_hook_input("/proj/gems_service.py")))
    with pytest.raises(SystemExit) as exc:
        from pre_read_intercept import main
        main()
    assert exc.value.code == 2
    out = capsys.readouterr().out
    assert "wiki/entities/GemsService.md" in out


def test_allows_mapped_file_when_wiki_already_read(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    wiki = tmp_path / "wiki"
    wiki.mkdir()
    (wiki / ".source-map.json").write_text(
        '{"gems_service.py": ["wiki/entities/GemsService.md"]}', encoding="utf-8"
    )
    (wiki / ".session-reads.tmp").write_text(
        "wiki/entities/GemsService.md\n", encoding="utf-8"
    )
    monkeypatch.setattr("sys.stdin", StringIO(make_hook_input("/proj/gems_service.py")))
    with pytest.raises(SystemExit) as exc:
        from pre_read_intercept import main
        main()
    assert exc.value.code == 0


def test_allows_when_no_source_map(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr("sys.stdin", StringIO(make_hook_input("/proj/any.py")))
    with pytest.raises(SystemExit) as exc:
        from pre_read_intercept import main
        main()
    assert exc.value.code == 0
