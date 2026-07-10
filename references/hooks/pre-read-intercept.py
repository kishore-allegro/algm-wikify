#!/usr/bin/env python
"""PreToolUse/Read hook: block source file reads until wiki page is consulted first."""
import sys
import json
from pathlib import Path

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')


def main():
    raw = sys.stdin.read()
    try:
        data = json.loads(raw)
    except json.JSONDecodeError:
        sys.exit(0)

    file_path = data.get("tool_input", {}).get("file_path", "")
    if not file_path:
        sys.exit(0)

    basename = Path(file_path).name
    root = Path.cwd()
    source_map_path = root / "wiki" / ".source-map.json"

    if not source_map_path.exists():
        sys.exit(0)

    source_map = json.loads(source_map_path.read_text(encoding="utf-8"))
    wiki_pages = source_map.get(basename, [])
    if not wiki_pages:
        sys.exit(0)

    session_reads_path = root / "wiki" / ".session-reads.tmp"
    if session_reads_path.exists():
        session_reads = set(
            session_reads_path.read_text(encoding="utf-8").strip().splitlines()
        )
    else:
        session_reads = set()

    for page in wiki_pages:
        if page in session_reads:
            sys.exit(0)

    pages_str = "\n   ".join(wiki_pages)
    print(
        f"📖 Wiki covers this file. Read this first:\n   {pages_str}\n"
        f"   Then re-issue your Read call."
    )
    sys.exit(2)


if __name__ == "__main__":
    main()
