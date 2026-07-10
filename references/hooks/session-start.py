#!/usr/bin/env python
"""SessionStart hook: inject wiki/index.md into model context and clear session state."""
import sys
import json
from pathlib import Path

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')


def main():
    sys.stdin.read()  # consume hook JSON — session_id not needed here
    root = Path.cwd()
    index = root / "wiki" / "index.md"
    session_reads = root / "wiki" / ".session-reads.tmp"

    # Always clear session reads at start of new session
    if (root / "wiki").exists():
        session_reads.write_text("", encoding="utf-8")

    if not index.exists():
        return

    source_map = root / "wiki" / ".source-map.json"
    n_files = 0
    if source_map.exists():
        n_files = len(json.loads(source_map.read_text(encoding="utf-8")))

    content = index.read_text(encoding="utf-8")
    print(f"📚 Wiki active — {n_files} source files mapped. Check index before reading source files.")
    print("---")
    print(content)


if __name__ == "__main__":
    main()
