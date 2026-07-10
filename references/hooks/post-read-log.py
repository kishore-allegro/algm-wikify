#!/usr/bin/env python
"""PostToolUse/Read hook: track wiki page reads in session state; log covered_read events."""
import sys
import json
import os
from pathlib import Path
from datetime import datetime, timezone

DEFAULT_LOG = Path.home() / ".claude" / "metrics" / "wikify-log.jsonl"


def get_log_path() -> Path:
    return Path(os.environ.get("WIKIFY_LOG", str(DEFAULT_LOG)))


def append_event(event: dict) -> None:
    log = get_log_path()
    log.parent.mkdir(parents=True, exist_ok=True)
    with log.open("a", encoding="utf-8") as f:
        f.write(json.dumps(event) + "\n")


def main():
    raw = sys.stdin.read()
    try:
        data = json.loads(raw)
    except json.JSONDecodeError:
        return

    file_path = data.get("tool_input", {}).get("file_path", "")
    if not file_path:
        return

    root = Path.cwd()
    p = Path(file_path)

    # If this is a wiki page read, record it in session-reads.tmp
    try:
        rel = p.relative_to(root)
        rel_str = str(rel).replace("\\", "/")
        if rel_str.startswith("wiki/") and rel_str.endswith(".md"):
            session_reads_path = root / "wiki" / ".session-reads.tmp"
            session_reads_path.parent.mkdir(parents=True, exist_ok=True)
            with session_reads_path.open("a", encoding="utf-8") as f:
                f.write(rel_str + "\n")
            return
    except ValueError:
        pass

    # Check if this is a covered source file
    source_map_path = root / "wiki" / ".source-map.json"
    if not source_map_path.exists():
        return

    source_map = json.loads(source_map_path.read_text(encoding="utf-8"))
    basename = p.name
    wiki_pages = source_map.get(basename, [])
    if not wiki_pages:
        return

    session_reads_path = root / "wiki" / ".session-reads.tmp"
    if session_reads_path.exists():
        session_reads = set(
            session_reads_path.read_text(encoding="utf-8").strip().splitlines()
        )
    else:
        session_reads = set()

    wiki_first = any(page in session_reads for page in wiki_pages)
    append_event({
        "ts": datetime.now(timezone.utc).isoformat(),
        "type": "covered_read",
        "session_id": data.get("session_id", ""),
        "file": basename,
        "wiki_page": wiki_pages[0],
        "wiki_first": wiki_first,
        "project": root.name,
    })


if __name__ == "__main__":
    main()
