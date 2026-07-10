import json
import pytest
from io import StringIO
from pathlib import Path


def make_hook_input(file_path):
    return json.dumps({
        "session_id": "s1",
        "tool_name": "Read",
        "tool_input": {"file_path": file_path},
        "tool_response": {"content": "file content here"},
    })


def test_records_wiki_read_in_session_tmp(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    wiki = tmp_path / "wiki"
    wiki.mkdir()
    (wiki / ".session-reads.tmp").write_text("", encoding="utf-8")
    monkeypatch.setattr(
        "sys.stdin",
        StringIO(make_hook_input(str(tmp_path / "wiki" / "entities" / "GemsService.md"))),
    )
    from post_read_log import main
    main()
    content = (wiki / ".session-reads.tmp").read_text(encoding="utf-8")
    assert "wiki/entities/GemsService.md" in content


def test_logs_covered_read_wiki_first_true(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    wiki = tmp_path / "wiki"
    wiki.mkdir()
    (wiki / ".source-map.json").write_text(
        '{"gems_service.py": ["wiki/entities/GemsService.md"]}', encoding="utf-8"
    )
    (wiki / ".session-reads.tmp").write_text(
        "wiki/entities/GemsService.md\n", encoding="utf-8"
    )
    log_path = tmp_path / "wikify-log.jsonl"
    monkeypatch.setenv("WIKIFY_LOG", str(log_path))
    monkeypatch.setattr(
        "sys.stdin", StringIO(make_hook_input(str(tmp_path / "gems_service.py")))
    )
    from post_read_log import main
    main()
    events = [json.loads(l) for l in log_path.read_text().strip().splitlines() if l]
    covered = [e for e in events if e.get("type") == "covered_read"]
    assert len(covered) == 1
    assert covered[0]["wiki_first"] is True
    assert covered[0]["file"] == "gems_service.py"


def test_logs_covered_read_wiki_first_false(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    wiki = tmp_path / "wiki"
    wiki.mkdir()
    (wiki / ".source-map.json").write_text(
        '{"gems_service.py": ["wiki/entities/GemsService.md"]}', encoding="utf-8"
    )
    (wiki / ".session-reads.tmp").write_text("", encoding="utf-8")
    log_path = tmp_path / "wikify-log.jsonl"
    monkeypatch.setenv("WIKIFY_LOG", str(log_path))
    monkeypatch.setattr(
        "sys.stdin", StringIO(make_hook_input(str(tmp_path / "gems_service.py")))
    )
    from post_read_log import main
    main()
    events = [json.loads(l) for l in log_path.read_text().strip().splitlines() if l]
    covered = [e for e in events if e.get("type") == "covered_read"]
    assert covered[0]["wiki_first"] is False
